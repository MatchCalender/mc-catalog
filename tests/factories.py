"""Small helpers that put rows in a test database."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import League, Sport, Team, TeamLeague


def add_team(session: Session, name: str, slug: str, sport: str, leagues: list[str], **fields) -> Team:
    sport_row = session.scalar(select(Sport).where(Sport.slug == sport))
    team = Team(name=name, slug=slug, sport_id=sport_row.id, **fields)
    session.add(team)
    session.flush()
    for league_slug in leagues:
        league = session.scalar(select(League).where(League.slug == league_slug))
        session.add(TeamLeague(team_id=team.id, league_id=league.id))
    session.commit()
    return team
