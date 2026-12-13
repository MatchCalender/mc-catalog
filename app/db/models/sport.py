from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Sport(Base):
    __tablename__ = 'sport'

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String, unique=True)
    name: Mapped[str]
    icon: Mapped[str]

    leagues: Mapped[list['League']] = relationship(back_populates='sport')  # noqa: F821
