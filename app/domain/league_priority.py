"""Order of leagues in the lists and on the front page. Ported from the old website."""

# Weights reflect reach beyond one country. Single-country leagues stay low
# and rely on REGION_BOOST to lead for their own visitors.
LEAGUE_WEIGHTS: dict[str, float] = {
    # International tournaments and global series
    'uefa-champions-league': 190,
    'european-championship': 190,
    'formula-1': 145,
    'iihf-world-championship': 130,
    'iihf-world-junior-championship': 125,
    'uefa-nations-league': 120,
    'uefa-europa-league': 90,
    'uefa-conference-league': 65,
    'uefa-womens-nations-league': 45,
    'pga-tour': 45,
    # Domestic leagues with a worldwide following
    'premier-league': 140,
    'bundesliga': 135,
    'la-liga': 135,
    'serie-a': 130,
    'ligue-1': 110,
    'nhl': 100,
    'nba': 95,
    # Single-country leagues and cups
    'fa-cup': 40,
    'allsvenskan': 35,
    'shl': 35,
    'primeira-liga': 35,
    'brasileir-o': 35,
    'eredivisie': 30,
    'championship': 30,
    'efl-cup': 30,
    'sdhl': 25,
    'sbl-herrar': 20,
    'sbl-damer': 20,
    # Finished; kept at the bottom of the league lists
    'fifa-world-cup-2026': 10,
}
DEFAULT_LEAGUE_WEIGHT = 10

# Lifts a single-country league (weight ~35) above the top global leagues
# for that country's own visitors.
REGION_BOOST = 120

REGION_LEAGUES: dict[str, set[str]] = {
    'SE': {'allsvenskan', 'shl', 'sdhl', 'sbl-herrar', 'sbl-damer'},
    'GB': {'premier-league', 'fa-cup', 'efl-cup', 'championship'},
    'US': {'nhl', 'nba'},
    'CA': {'nhl', 'nba'},
    'DE': {'bundesliga'},
    'ES': {'la-liga'},
    'IT': {'serie-a'},
    'FR': {'ligue-1'},
    'PT': {'primeira-liga'},
    'NL': {'eredivisie'},
    'BR': {'brasileir-o'},
}


def region_boost(league_slug: str, region: str | None) -> float:
    """REGION_BOOST for a visitor's own domestic league, else 0. `region` is an upper-case country code."""
    return REGION_BOOST if region and league_slug in REGION_LEAGUES.get(region, ()) else 0


def league_weight(league_slug: str, region: str | None = None) -> float:
    return LEAGUE_WEIGHTS.get(league_slug, DEFAULT_LEAGUE_WEIGHT) + region_boost(league_slug, region)
