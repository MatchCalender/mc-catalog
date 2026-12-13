from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Standing(Base):
    __tablename__ = 'standing'
    __table_args__ = (UniqueConstraint('league_id', 'group_label', 'team_id'),)

    id: Mapped[int] = mapped_column(primary_key=True)
    league_id: Mapped[int] = mapped_column(ForeignKey('league.id'), index=True)
    team_id: Mapped[int] = mapped_column(ForeignKey('team.id'))
    season_year: Mapped[int]
    group_label: Mapped[str]
    position: Mapped[int]
    played: Mapped[int] = mapped_column(default=0)
    won: Mapped[int] = mapped_column(default=0)
    drawn: Mapped[int] = mapped_column(default=0)
    lost: Mapped[int] = mapped_column(default=0)
    goal_difference: Mapped[int] = mapped_column(default=0)
    points: Mapped[int] = mapped_column(default=0)
    note: Mapped[str | None]
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class SeasonStats(Base):
    __tablename__ = 'season_stats'

    league_id: Mapped[int] = mapped_column(ForeignKey('league.id'), primary_key=True)
    season_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    regular_season_count: Mapped[int] = mapped_column(default=0)
    published: Mapped[bool] = mapped_column(default=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
