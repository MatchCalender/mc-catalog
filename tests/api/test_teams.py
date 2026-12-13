from app.crests.store import save_crest
from tests.factories import add_team


def _slugs(response):
    return [team['slug'] for team in response.json()]


def test_team_lists_all_its_leagues_once(seeded_client, db_session):
    add_team(db_session, 'Arsenal', 'arsenal', 'football', ['premier-league', 'uefa-champions-league'], short_code='ARS')
    team = seeded_client.get('/v1/teams?sport=football').json()[0]
    assert team['name'] == 'Arsenal'
    assert team['sport'] == 'football'
    assert team['short_code'] == 'ARS'
    assert [league['slug'] for league in team['leagues']] == ['premier-league', 'uefa-champions-league']


def test_sport_and_league_filters(seeded_client, db_session):
    add_team(db_session, 'Arsenal', 'arsenal', 'football', ['premier-league'])
    add_team(db_session, 'Frölunda HC', 'frolunda-hc', 'hockey', ['shl'])
    assert _slugs(seeded_client.get('/v1/teams?sport=hockey')) == ['frolunda-hc']
    assert _slugs(seeded_client.get('/v1/teams?league=premier-league')) == ['arsenal']
    assert _slugs(seeded_client.get('/v1/teams')) == ['arsenal', 'frolunda-hc']


def test_filtering_by_league_keeps_the_teams_other_leagues(seeded_client, db_session):
    add_team(db_session, 'Arsenal', 'arsenal', 'football', ['premier-league', 'fa-cup'])
    team = seeded_client.get('/v1/teams?league=fa-cup').json()[0]
    assert len(team['leagues']) == 2


def test_most_leagues_first_then_name(seeded_client, db_session):
    add_team(db_session, 'Aston Villa', 'aston-villa', 'football', ['premier-league'])
    add_team(db_session, 'Chelsea', 'chelsea', 'football', ['premier-league', 'fa-cup'])
    add_team(db_session, 'Brentford', 'brentford', 'football', ['premier-league'])
    assert _slugs(seeded_client.get('/v1/teams')) == ['chelsea', 'aston-villa', 'brentford']


def test_search_and_limit(seeded_client, db_session):
    add_team(db_session, 'Arsenal', 'arsenal', 'football', ['premier-league'])
    add_team(db_session, 'Aston Villa', 'aston-villa', 'football', ['premier-league'])
    add_team(db_session, 'Chelsea', 'chelsea', 'football', ['premier-league'])
    assert _slugs(seeded_client.get('/v1/teams?q=arse')) == ['arsenal']
    assert len(seeded_client.get('/v1/teams?limit=2').json()) == 2
    assert seeded_client.get('/v1/teams?limit=0').status_code == 422


def test_excluded_and_single_pickable_leagues(seeded_client, db_session):
    add_team(db_session, 'Sweden', 'sweden', 'football', ['fifa-world-cup-2026'])
    add_team(db_session, 'Formula 1', 'formula-1', 'motorsport', ['formula-1'])
    add_team(db_session, 'Ferrari', 'ferrari', 'motorsport', ['formula-1'])
    assert _slugs(seeded_client.get('/v1/teams')) == ['formula-1']


def test_formula_1_carries_its_event_types(seeded_client, db_session):
    add_team(db_session, 'Formula 1', 'formula-1', 'motorsport', ['formula-1'])
    league = seeded_client.get('/v1/teams/formula-1').json()['leagues'][0]
    assert [event_type['key'] for event_type in league['event_types']] == ['race', 'qualifying', 'sprint', 'practice']


def test_same_slug_in_two_sports_is_two_teams(seeded_client, db_session):
    add_team(db_session, 'Sweden', 'sweden', 'football', ['uefa-nations-league'])
    add_team(db_session, 'Sweden', 'sweden', 'hockey', ['iihf-world-championship', 'iihf-world-junior-championship'])
    assert seeded_client.get('/v1/teams/sweden').json()['sport'] == 'hockey'  # most leagues
    assert seeded_client.get('/v1/teams/sweden?sport=football').json()['sport'] == 'football'


def test_unknown_team_is_404(seeded_client):
    assert seeded_client.get('/v1/teams/nobody').status_code == 404


def test_crest_is_served_and_versioned_by_content(seeded_client, db_session):
    team = add_team(db_session, 'Arsenal', 'arsenal', 'football', ['premier-league'], crest_source_url='https://x/a.svg')
    assert seeded_client.get('/v1/teams/arsenal').json()['icon'] == 'https://x/a.svg'  # no stored crest yet

    save_crest(db_session, team.id, b'png-bytes')
    db_session.commit()
    icon = seeded_client.get('/v1/teams/arsenal').json()['icon']
    assert icon.startswith(f'/v1/teams/{team.id}/crest.png?v=')

    crest = seeded_client.get(f'/v1/teams/{team.id}/crest.png')
    assert crest.content == b'png-bytes'
    assert crest.headers['content-type'] == 'image/png'
    assert 'max-age' in crest.headers['cache-control']


def test_missing_crest_is_404(seeded_client):
    assert seeded_client.get('/v1/teams/999/crest.png').status_code == 404
