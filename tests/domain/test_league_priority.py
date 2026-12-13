from app.db.seed.reference_data import slugify
from app.domain.league_priority import LEAGUE_WEIGHTS, league_weight


def test_known_and_unknown_leagues():
    assert league_weight('premier-league') == 140
    assert league_weight('some-new-league') == 10


def test_region_boost_only_for_own_leagues():
    assert league_weight('shl', 'SE') == 155
    assert league_weight('shl', 'US') == 35
    assert league_weight('shl', None) == 35


def test_slugs_match_the_weight_table():
    # The old site used these slugs in URLs and calendar links; they must not drift.
    assert slugify('Brasileirão') == 'brasileir-o'
    assert slugify('SBL Herrar') == 'sbl-herrar'
    assert slugify('UEFA Champions League') in LEAGUE_WEIGHTS
