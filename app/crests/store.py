"""The only code that reads or writes crest image bytes. Today they live in Postgres (table team_crest)."""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha1

from sqlalchemy.orm import Session

from app.db.models import TeamCrest


@dataclass(frozen=True)
class StoredCrest:
    data: bytes
    content_type: str


def load_crest(session: Session, team_id: int) -> StoredCrest | None:
    row = session.get(TeamCrest, team_id)
    return StoredCrest(row.data, row.content_type) if row else None


def save_crest(session: Session, team_id: int, data: bytes, content_type: str = 'image/png') -> None:
    row = session.get(TeamCrest, team_id)
    if row is None:
        row = TeamCrest(team_id=team_id)
        session.add(row)
    row.data = data
    row.content_type = content_type
    row.content_hash = sha1(data).hexdigest()
    row.updated_at = datetime.now(timezone.utc)
