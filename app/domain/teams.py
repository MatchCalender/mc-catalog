"""Which teams the pickers show, and in what order. Pure functions over TeamListing, no SQL."""

from dataclasses import replace

from app.db.repositories.teams import TeamListing
from app.domain.search import match_score

# Leagues left out of team search (their teams are not something a visitor follows).
# 'IIHF World Championship' is kept exactly as the old site had it; that spelling never matched
# a real league slug, so national hockey teams are still listed. Decide before cutover.
EXCLUDED_LEAGUE_SLUGS = {'fifa-world-cup-2026', 'IIHF World Championship'}

# Leagues where the only pickable "team" is one pseudo team named like the league.
SINGLE_PICKABLE: dict[str, str] = {
    'formula-1': 'formula-1',
    'pga-tour': 'pga-tour',
}


def _pickable_leagues(listing: TeamListing) -> list[tuple[str, str]]:
    return [
        (name, slug) for name, slug in listing.leagues
        if slug not in EXCLUDED_LEAGUE_SLUGS and SINGLE_PICKABLE.get(slug, listing.slug) == listing.slug
    ]


def pickable_teams(listings: list[TeamListing], sport: str | None = None) -> list[TeamListing]:
    teams = []
    for listing in listings:
        if sport and listing.sport_slug != sport:
            continue
        leagues = _pickable_leagues(listing)
        if leagues:
            teams.append(replace(listing, leagues=leagues))
    return teams


def search_teams(teams: list[TeamListing], league: str | None, query: str | None, limit: int) -> list[TeamListing]:
    if league:
        teams = [team for team in teams if any(slug == league for _, slug in team.leagues)]
    if not query:
        return sorted(teams, key=lambda team: (-len(team.leagues), team.name.lower()))[:limit]

    scored = []
    for team in teams:
        fields = (team.name, *(name for name, _ in team.leagues), *(slug for _, slug in team.leagues))
        score = match_score(query, *fields)
        if score > 0:
            scored.append((score, team))
    scored.sort(key=lambda pair: (-pair[0], -len(pair[1].leagues), pair[1].name.lower()))
    return [team for _, team in scored][:limit]


def find_team(listings: list[TeamListing], slug: str, sport: str | None = None) -> TeamListing | None:
    """The team with this slug, with all its leagues (no picker filters, as before).
    If several sports have a team with this slug, the one in most leagues."""
    candidates = [team for team in listings if team.slug == slug and (not sport or team.sport_slug == sport)]
    return max(candidates, key=lambda team: len(team.leagues), default=None)
