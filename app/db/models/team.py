from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, LargeBinary, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Team(Base):
    """One row per club. Which leagues it plays in is in team_league."""

    __tablename__ = 'team'

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String, unique=True)
    name: Mapped[str]
    short_code: Mapped[str | None]
    crest_source_url: Mapped[str | None]


class TeamLeague(Base):
    __tablename__ = 'team_league'

    team_id: Mapped[int] = mapped_column(ForeignKey('team.id'), primary_key=True)
    league_id: Mapped[int] = mapped_column(ForeignKey('league.id'), primary_key=True)


class TeamCrest(Base):
    """The cropped crest image. Read and written only through app/crests/store.py."""

    __tablename__ = 'team_crest'

    team_id: Mapped[int] = mapped_column(ForeignKey('team.id'), primary_key=True)
    content_type: Mapped[str] = mapped_column(default='image/png')
    data: Mapped[bytes] = mapped_column(LargeBinary)
    content_hash: Mapped[str]
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
