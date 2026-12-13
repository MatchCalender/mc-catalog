from fastapi import Query

REGION_QUERY = Query(
    default=None,
    min_length=2,
    max_length=2,
    pattern='^[A-Za-z]{2}$',
    description='ISO 3166-1 alpha-2 country code, guessed client-side, to nudge the visitor\'s domestic league',
)
