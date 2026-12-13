"""Where a crest is served from, and for how long it may be cached."""

CREST_CACHE_CONTROL = 'public, max-age=86400'


def crest_path(team_id: int, content_hash: str) -> str:
    """The version in the query string changes with the image, so a new crest is never served stale."""
    return f'/v1/teams/{team_id}/crest.png?v={content_hash[:8]}'
