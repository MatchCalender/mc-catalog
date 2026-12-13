from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crests.url import crest_path
from app.db.models import League, Sport, Team, TeamCrest, TeamLeague


@dataclass
class TeamListing:
    """A team with the leagues it plays in, as the team endpoints need it."""

    id: int
    slug: str
    name: str
    sport_slug: str
    short_code: str | None
    icon: str | None  # crest url
    leagues: list[tuple[str, str]] = field(default_factory=list)  # (name, slug), in league id order


def load_team_listings(session: Session) -> list[TeamListing]:
    statement = (
        select(Team, Sport.slug, League.name, League.slug, TeamCrest.content_hash)
        .join(Sport, Sport.id == Team.sport_id)
        .join(TeamLeague, TeamLeague.team_id == Team.id)
        .join(League, League.id == TeamLeague.league_id)
        .outerjoin(TeamCrest, TeamCrest.team_id == Team.id)
        .order_by(Team.id, League.id)
    )
    listings: dict[int, TeamListing] = {}
    for team, sport_slug, league_name, league_slug, crest_hash in session.execute(statement):
        listing = listings.get(team.id)
        if listing is None:
            icon = crest_path(team.id, crest_hash) if crest_hash else team.crest_source_url
            listing = listings[team.id] = TeamListing(
                id=team.id, slug=team.slug, name=team.name, sport_slug=sport_slug,
                short_code=team.short_code, icon=icon,
            )
        listing.leagues.append((league_name, league_slug))
    return list(listings.values())
