"""Sports and leagues the catalog knows about. Ported from the old shared/leagues.py.

Run with: python -m app.db.seed.reference_data   (safe to repeat)
"""

import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import League, Sport
from app.db.session import SessionLocal

# sport slug -> (name, icon, [league display names in insertion order])
SPORTS: dict[str, tuple[str, str, list[str]]] = {
    'football': ('Football', 'football', [
        'Premier League', 'UEFA Champions League', 'UEFA Conference League', 'FA Cup', 'EFL Cup',
        'UEFA Europa League', 'Allsvenskan', 'FIFA World Cup 2026', 'Bundesliga', 'Eredivisie',
        'Brasileirão', 'La Liga', 'Ligue 1', 'Championship', 'Primeira Liga', 'European Championship',
        'Serie A', 'UEFA Nations League', "UEFA Women's Nations League",
    ]),
    'hockey': ('Hockey', 'hockey', [
        'SHL', 'SDHL', 'IIHF World Championship', 'IIHF World Junior Championship', 'NHL',
    ]),
    'basketball': ('Basketball', 'basketball', ['SBL Herrar', 'SBL Damer', 'NBA']),
    'motorsport': ('Motorsport', 'flag', ['Formula 1']),
    'golf': ('Golf', 'golf', ['PGA Tour']),
}


def slugify(name: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def seed_reference_data(session: Session) -> None:
    for sport_slug, (sport_name, icon, league_names) in SPORTS.items():
        sport = session.scalar(select(Sport).where(Sport.slug == sport_slug))
        if sport is None:
            sport = Sport(slug=sport_slug, name=sport_name, icon=icon)
            session.add(sport)
            session.flush()
        for league_name in league_names:
            slug = slugify(league_name)
            if session.scalar(select(League).where(League.slug == slug)) is None:
                session.add(League(sport_id=sport.id, slug=slug, name=league_name))
    session.commit()


if __name__ == '__main__':
    with SessionLocal() as session:
        seed_reference_data(session)
    print('reference data seeded')
