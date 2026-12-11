
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class AuditStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class AuditCreate(BaseModel):
    project_name: str = Field(min_length=1, max_length=150)
    target: str = Field(min_length=1, max_length=500)
    authorization_confirmed: bool = False


class Audit(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    project_name: str
    target: str
    status: AuditStatus = AuditStatus.PENDING
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
