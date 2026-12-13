from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session

from app.api.schemas.sports import EventTypeOut, LeagueOut
from app.api.schemas.teams import TeamOut
from app.crests.store import load_crest
from app.crests.url import CREST_CACHE_CONTROL
from app.db.repositories.teams import TeamListing, load_team_listings
from app.db.session import get_session
from app.domain.event_types import event_types_for
from app.domain.teams import find_team, pickable_teams, search_teams

router = APIRouter()


def _team_out(team: TeamListing) -> TeamOut:
    return TeamOut(
        name=team.name,
        slug=team.slug,
        sport=team.sport_slug,
        icon=team.icon,
        short_code=team.short_code,
        leagues=[
            LeagueOut(
                name=name,
                slug=slug,
                event_types=[EventTypeOut(**vars(event_type)) for event_type in event_types_for(slug)],
            )
            for name, slug in team.leagues
        ],
    )


@router.get('/teams', response_model=list[TeamOut])
def list_teams(
    sport: str | None = None,
    league: str | None = None,
    q: str | None = None,
    limit: int = Query(default=12, ge=1, le=200),
    session: Session = Depends(get_session),
):
    teams = pickable_teams(load_team_listings(session), sport)
    return [_team_out(team) for team in search_teams(teams, league, q, limit)]


@router.get('/teams/{team_slug}', response_model=TeamOut)
def get_team(team_slug: str, sport: str | None = None, session: Session = Depends(get_session)):
    team = find_team(load_team_listings(session), team_slug, sport)
    if team is None:
        raise HTTPException(status_code=404, detail='Team not found')
    return _team_out(team)


@router.get('/teams/{team_id}/crest.png')
def team_crest(team_id: int, session: Session = Depends(get_session)):
    crest = load_crest(session, team_id)
    if crest is None:
        raise HTTPException(status_code=404, detail='No crest for this team')
    return Response(content=crest.data, media_type=crest.content_type, headers={'Cache-Control': CREST_CACHE_CONTROL})
