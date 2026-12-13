"""Per-league event types a subscriber can leave out of their calendar.

Only the list of types lives here. The classifier that decides which type a fixture is
belongs to mc-calendar, which builds the feeds.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class EventType:
    key: str
    label: str
    description: str
    default: bool


EVENT_TYPES: dict[str, tuple[EventType, ...]] = {
    'formula-1': (
        EventType('race', 'Race', 'The Grand Prix itself', default=True),
        EventType('qualifying', 'Qualifying', 'Sets the grid for the race', default=True),
        EventType('sprint', 'Sprint', 'Sprint and Sprint Qualifying', default=True),
        EventType('practice', 'Practice', 'FP1, FP2 and FP3', default=False),
    ),
}


def event_types_for(league_slug: str) -> tuple[EventType, ...]:
    return EVENT_TYPES.get(league_slug, ())
