from pydantic import BaseModel

from app.api.schemas.sports import LeagueOut


class TeamOut(BaseModel):
    name: str
    slug: str
    sport: str
    icon: str | None = None
    short_code: str | None = None
    leagues: list[LeagueOut]
