"""One-off import from the old site's database into the catalog.

Exists so catalog has data before mc-ingest does. Safe to repeat: teams are matched by (sport, slug)
and fixtures by their fixture_ref, so a second run updates instead of duplicating.

Old model                              New model
team row per (club, league)       ->   one team per (sport, slug) + team_league rows
match row per team and game       ->   one fixture per game (the '_home' / '_away' / '_extra' rows are merged)
team.icon_data                    ->   team_crest

Run:  OLD_DATABASE_URL=postgresql://... python -m app.db.importers.old_site
"""

import os
from collections import defaultdict
from datetime import datetime, timezone

from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session

from app.crests.store import save_crest
from app.db.models import Fixture, FixtureRef, League, Sport, Team, TeamLeague
from app.db.session import SessionLocal

SOURCE = 'old-site'
PERSPECTIVE_SUFFIXES = ('_home', '_away', '_extra')
# Leagues whose "away team" column holds the session or tournament name, not a club.
TITLE_IN_AWAY_COLUMN = {'formula-1', 'pga-tour'}


def event_key(external_id: str) -> str:
    for suffix in PERSPECTIVE_SUFFIXES:
        if external_id.endswith(suffix):
            return external_id[: -len(suffix)]
    return external_id


def classify_f1_session(name: str) -> str:
    name = name.strip().lower()
    if 'sprint' in name:
        return 'sprint'
    if name.startswith('practice'):
        return 'practice'
    if name == 'qualifying':
        return 'qualifying'
    if name == 'race':
        return 'race'
    return 'game'


def as_utc(moment: datetime | str | None) -> datetime | None:
    if moment is None:
        return None
    if isinstance(moment, str):  # SQLite (tests) returns raw timestamps as text, Postgres returns datetimes
        moment = datetime.fromisoformat(moment)
    return moment.replace(tzinfo=timezone.utc) if moment.tzinfo is None else moment.astimezone(timezone.utc)


def import_teams(old: Session, catalog: Session) -> dict[tuple[int, str], int]:
    """Returns {(old league id, team name): catalog team id}."""
    sports = {sport.slug: sport.id for sport in catalog.scalars(select(Sport))}
    leagues = {league.slug: league.id for league in catalog.scalars(select(League))}
    old_leagues = {
        row.id: (row.slug, row.sport_slug)
        for row in old.execute(text('select l.id, l.slug, s.slug as sport_slug from league l join sport s on s.id = l.sport_id'))
    }

    lookup: dict[tuple[int, str], int] = {}
    teams: dict[tuple[str, str], Team] = {}
    crest_done: set[int] = set()
    rows = old.execute(text(
        'select id, name, slug, league_id, icon, icon_data, icon_content_type, short_code from team order by id'
    ))
    for row in rows:
        league_slug, sport_slug = old_leagues[row.league_id]
        if sport_slug not in sports or league_slug not in leagues:
            continue
        key = (sport_slug, row.slug)
        team = teams.get(key) or catalog.scalar(
            select(Team).where(Team.sport_id == sports[sport_slug], Team.slug == row.slug)
        )
        if team is None:
            team = Team(sport_id=sports[sport_slug], slug=row.slug, name=row.name)
            catalog.add(team)
            catalog.flush()
        teams[key] = team
        team.short_code = team.short_code or row.short_code
        team.crest_source_url = team.crest_source_url or row.icon
        if row.icon_data and team.id not in crest_done:
            save_crest(catalog, team.id, bytes(row.icon_data), row.icon_content_type or 'image/png')
            crest_done.add(team.id)
        if catalog.get(TeamLeague, (team.id, leagues[league_slug])) is None:
            catalog.add(TeamLeague(team_id=team.id, league_id=leagues[league_slug]))
        lookup[(row.league_id, row.name)] = team.id
    catalog.flush()
    return lookup


def import_fixtures(old: Session, catalog: Session, team_lookup: dict[tuple[int, str], int]) -> int:
    leagues = {league.slug: league.id for league in catalog.scalars(select(League))}
    old_league_slug = {row.id: row.slug for row in old.execute(text('select id, slug from league'))}
    team_league = {row.id: row.league_id for row in old.execute(text('select id, league_id from team'))}

    games: dict[str, list] = defaultdict(list)
    for match in old.execute(text('select * from "match" order by id')):
        games[event_key(match.external_id)].append(match)

    now = datetime.now(timezone.utc)
    imported = 0
    for key, rows in games.items():
        # Prefer the home row: its fields are the game's, the others are copies from another team's view.
        match = next((row for row in rows if row.external_id.endswith('_home')), rows[0])
        old_league_id = team_league.get(match.team_id)
        league_slug = old_league_slug.get(old_league_id)
        if league_slug not in leagues:
            continue

        home_id = team_lookup.get((old_league_id, match.home_team))
        away_id = team_lookup.get((old_league_id, match.away_team))
        title, event_type = None, 'game'
        if league_slug in TITLE_IN_AWAY_COLUMN:
            title, away_id = match.away_team, None
            event_type = classify_f1_session(match.away_team) if league_slug == 'formula-1' else 'game'

        ref = catalog.scalar(select(FixtureRef).where(FixtureRef.source == SOURCE, FixtureRef.external_id == key))
        fixture = catalog.get(Fixture, ref.fixture_id) if ref else Fixture(version=1)
        fixture.league_id = leagues[league_slug]
        fixture.home_team_id, fixture.away_team_id = home_id, away_id
        fixture.title, fixture.event_type = title, event_type
        fixture.kickoff_at, fixture.ends_at = as_utc(match.start_time), as_utc(match.end_time)
        fixture.venue = match.venue
        fixture.status = match.status or 'scheduled'
        fixture.home_score, fixture.away_score = match.home_score, match.away_score
        fixture.is_playoff, fixture.overtime, fixture.shootout = match.is_playoff, match.overtime, match.shootout
        fixture.updated_at = now
        if ref is None:
            catalog.add(fixture)
            catalog.flush()
            catalog.add(FixtureRef(fixture_id=fixture.id, source=SOURCE, external_id=key))
        imported += 1
    catalog.flush()
    return imported


def main() -> None:
    old_engine = create_engine(os.environ['OLD_DATABASE_URL'].replace('postgresql://', 'postgresql+psycopg://', 1))
    with Session(old_engine) as old, SessionLocal() as catalog:
        lookup = import_teams(old, catalog)
        fixtures = import_fixtures(old, catalog, lookup)
        catalog.commit()
    print(f'imported {len(set(lookup.values()))} teams, {fixtures} fixtures')


if __name__ == '__main__':
    main()
