from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


class TaskType(str, Enum):
    SYSTEM = "system"
    CODING = "coding"
    REASONING = "reasoning"
    GOOGLE_SHEETS_READ = "google_sheets_read"
    GOOGLE_SHEETS_WRITE = "google_sheets_write"
    GOOGLE_DOCS_CREATE = "google_docs_create"
    GOOGLE_DOCS_UPDATE = "google_docs_update"
    FILE_WRITE = "file_write"
    UNKNOWN = "unknown"


class TaskStatus(str, Enum):
    RECEIVED = "received"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass(slots=True)
class TaskContext:
    user_id: str
    instruction: str
    source: str = "cli"
    id: str = field(default_factory=lambda: str(uuid4()))
    status: TaskStatus = TaskStatus.RECEIVED
    created_at: datetime = field(default_factory=lambda: datetime.now(tz=timezone.utc))
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ToolAction:
    name: str
    args: dict[str, Any]
    requires_approval: bool = False
    destructive: bool = False
    external_write: bool = False


@dataclass(slots=True)
class ExecutionPlan:
    task_type: TaskType
    model_name: str
    summary: str
    actions: list[ToolAction]
    preview: str
    impact: str
    requires_approval: bool

