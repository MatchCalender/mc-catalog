from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class League(Base):
    __tablename__ = 'league'

    id: Mapped[int] = mapped_column(primary_key=True)
    sport_id: Mapped[int] = mapped_column(ForeignKey('sport.id'))
    slug: Mapped[str] = mapped_column(String, unique=True)
    name: Mapped[str]

    sport: Mapped['Sport'] = relationship(back_populates='leagues')  # noqa: F821
