def test_health(client):
    assert client.get('/health').json() == {'status': 'ok'}


def test_sports_empty_database(client):
    assert client.get('/v1/sports').json() == []


def test_sports_shape_matches_the_old_api(seeded_client):
    sports = seeded_client.get('/v1/sports').json()
    assert [sport['id'] for sport in sports] == ['football', 'hockey', 'basketball', 'motorsport', 'golf']
    football = sports[0]
    assert set(football) == {'id', 'label', 'icon', 'leagues'}
    # Champions League and European Championship tie on weight; ties are sorted by name, as before.
    assert [league['slug'] for league in football['leagues'][:2]] == ['european-championship', 'uefa-champions-league']
    assert football['leagues'][1] == {
        'name': 'UEFA Champions League', 'slug': 'uefa-champions-league',
        'supports_standings': False, 'event_types': [],
    }


def test_region_lifts_the_visitors_domestic_league(seeded_client):
    hockey = next(sport for sport in seeded_client.get('/v1/sports?region=se').json() if sport['id'] == 'hockey')
    assert hockey['leagues'][0]['slug'] == 'shl'


def test_region_must_be_two_letters(seeded_client):
    assert seeded_client.get('/v1/sports?region=swe').status_code == 422
