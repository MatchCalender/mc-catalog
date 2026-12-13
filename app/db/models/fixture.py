from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Fixture(Base):
    """ONE row per game. A session (F1) or a tournament (golf) has no home/away team and uses title."""

    __tablename__ = 'fixture'

    id: Mapped[int] = mapped_column(primary_key=True)
    league_id: Mapped[int] = mapped_column(ForeignKey('league.id'), index=True)
    home_team_id: Mapped[int | None] = mapped_column(ForeignKey('team.id'), index=True)
    away_team_id: Mapped[int | None] = mapped_column(ForeignKey('team.id'), index=True)
    title: Mapped[str | None]
    event_type: Mapped[str] = mapped_column(default='game')
    kickoff_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    venue: Mapped[str | None]
    status: Mapped[str] = mapped_column(default='scheduled')
    home_score: Mapped[int | None]
    away_score: Mapped[int | None]
    is_playoff: Mapped[bool] = mapped_column(default=False)
    overtime: Mapped[bool] = mapped_column(default=False)
    shootout: Mapped[bool] = mapped_column(default=False)
    version: Mapped[int] = mapped_column(default=1)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class FixtureRef(Base):
    """How an adapter identifies a fixture: (source, external_id) -> fixture."""

    __tablename__ = 'fixture_ref'
    __table_args__ = (UniqueConstraint('source', 'external_id'),)

    id: Mapped[int] = mapped_column(primary_key=True)
    fixture_id: Mapped[int] = mapped_column(ForeignKey('fixture.id'), index=True)
    source: Mapped[str] = mapped_column(String)
    external_id: Mapped[str] = mapped_column(String)
