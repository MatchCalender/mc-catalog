from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.crests.store import load_crest
from app.db.importers.old_site import classify_f1_session, event_key, import_fixtures, import_teams
from app.db.models import Fixture, FixtureRef, Team, TeamLeague

OLD_SCHEMA = """
create table sport (id integer primary key, slug text, name text, icon text);
create table league (id integer primary key, slug text, name text, sport_id integer);
create table team (id integer primary key, name text, slug text, league_id integer, icon text,
                   icon_data blob, icon_content_type text, short_code text);
create table "match" (id integer primary key, external_id text, home_team text, away_team text,
                      start_time timestamp, end_time timestamp, venue text, home_score integer,
                      away_score integer, status text, team_id integer, is_playoff boolean,
                      overtime boolean, shootout boolean);
"""


@pytest.fixture
def old_db():
    engine = create_engine('sqlite://', poolclass=StaticPool, connect_args={'check_same_thread': False})
    with engine.begin() as connection:
        for statement in OLD_SCHEMA.split(';'):
            if statement.strip():
                connection.execute(text(statement))
        connection.execute(text("insert into sport values (1, 'football', 'Football', 'football'), (2, 'motorsport', 'Motorsport', 'flag')"))
        connection.execute(text(
            "insert into league values (1, 'premier-league', 'Premier League', 1), "
            "(2, 'fa-cup', 'FA Cup', 1), (3, 'formula-1', 'Formula 1', 2)"
        ))
        # Arsenal exists once per league in the old model.
        connection.execute(text(
            "insert into team (id, name, slug, league_id, icon, icon_data, short_code) values "
            "(1, 'Arsenal', 'arsenal', 1, 'http://x/ars.svg', x'89504e47', 'ARS'), "
            "(2, 'Chelsea', 'chelsea', 1, null, null, null), "
            "(3, 'Arsenal', 'arsenal', 2, null, null, null), "
            "(4, 'Formula 1', 'formula-1', 3, null, null, null)"
        ))
        # One game = one row per team in the old model.
        connection.execute(text(
            "insert into \"match\" (id, external_id, home_team, away_team, start_time, status, team_id, home_score, away_score, "
            "is_playoff, overtime, shootout) values "
            "(1, '77_home', 'Arsenal', 'Chelsea', '2026-12-20 15:00:00', 'scheduled', 1, null, null, 0, 0, 0), "
            "(2, '77_away', 'Arsenal', 'Chelsea', '2026-12-20 15:00:00', 'scheduled', 2, null, null, 0, 0, 0), "
            "(3, 'gp1_home', 'Formula 1', 'Qualifying', '2026-12-19 14:00:00', 'scheduled', 4, null, null, 0, 0, 0)"
        ))
    with Session(engine) as session:
        yield session


def test_event_key_strips_the_perspective_suffix():
    assert event_key('77_home') == '77'
    assert event_key('77_away') == '77'
    assert event_key('77_extra') == '77'
    assert event_key('plain') == 'plain'


def test_f1_sessions_are_classified():
    assert classify_f1_session('Sprint Qualifying') == 'sprint'
    assert classify_f1_session('Practice 1') == 'practice'
    assert classify_f1_session('Race') == 'race'
    assert classify_f1_session('Something new') == 'game'


def test_one_team_for_the_same_club_in_two_leagues(old_db, seeded_client, db_session):
    import_teams(old_db, db_session)
    db_session.commit()
    arsenal = db_session.scalars(select(Team).where(Team.slug == 'arsenal')).all()
    assert len(arsenal) == 1
    assert len(db_session.scalars(select(TeamLeague).where(TeamLeague.team_id == arsenal[0].id)).all()) == 2
    assert arsenal[0].short_code == 'ARS'
    assert load_crest(db_session, arsenal[0].id).data == bytes.fromhex('89504e47')


def test_one_fixture_per_game(old_db, seeded_client, db_session):
    lookup = import_teams(old_db, db_session)
    assert import_fixtures(old_db, db_session, lookup) == 2
    db_session.commit()

    game = db_session.scalars(select(Fixture).where(Fixture.title.is_(None))).one()
    names = {team.id: team.name for team in db_session.scalars(select(Team))}
    assert (names[game.home_team_id], names[game.away_team_id]) == ('Arsenal', 'Chelsea')
    assert game.kickoff_at.replace(tzinfo=timezone.utc) == datetime(2026, 12, 20, 15, 0, tzinfo=timezone.utc)

    session_row = db_session.scalars(select(Fixture).where(Fixture.title == 'Qualifying')).one()
    assert (session_row.event_type, session_row.away_team_id) == ('qualifying', None)


def test_importing_twice_updates_instead_of_duplicating(old_db, seeded_client, db_session):
    for _ in range(2):
        import_fixtures(old_db, db_session, import_teams(old_db, db_session))
        db_session.commit()
    assert len(db_session.scalars(select(Fixture)).all()) == 2
    assert len(db_session.scalars(select(FixtureRef)).all()) == 2
    assert len(db_session.scalars(select(Team).where(Team.slug == 'arsenal')).all()) == 1
