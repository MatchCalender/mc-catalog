from pydantic import BaseModel


class EventTypeOut(BaseModel):
    key: str
    label: str
    description: str
    default: bool


class LeagueOut(BaseModel):
    name: str
    slug: str
    supports_standings: bool = False
    event_types: list[EventTypeOut] = []


class SportOut(BaseModel):
    id: str
    label: str
    icon: str
    leagues: list[LeagueOut]
