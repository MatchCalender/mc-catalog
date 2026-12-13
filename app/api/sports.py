from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import REGION_QUERY
from app.api.schemas.sports import LeagueOut, SportOut
from app.db.repositories.sports import list_sports_with_leagues
from app.db.session import get_session
from app.domain.league_priority import league_weight

router = APIRouter()


@router.get('/sports', response_model=list[SportOut])
def get_sports(session: Session = Depends(get_session), region: str | None = REGION_QUERY):
    region = region.upper() if region else None
    result = []
    for sport in list_sports_with_leagues(session):
        leagues = sorted(sport.leagues, key=lambda league: (-league_weight(league.slug, region), league.name))
        result.append(SportOut(
            id=sport.slug,
            label=sport.name,
            icon=sport.icon,
            leagues=[LeagueOut(name=league.name, slug=league.slug) for league in leagues],
        ))
    return result
