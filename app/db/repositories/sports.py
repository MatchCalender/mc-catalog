from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.models import Sport


def list_sports_with_leagues(session: Session) -> list[Sport]:
    statement = select(Sport).options(selectinload(Sport.leagues)).order_by(Sport.id)
    return list(session.scalars(statement))
