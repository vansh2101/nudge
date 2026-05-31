from uuid import UUID, uuid4
from enum import Enum
from typing import Dict, Any
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from sqlalchemy import types, func, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from config.constants import DEFAULT_TIMEZONE


# ================= Base Class =================
class Base(DeclarativeBase):
    pass


# ================= UUID Decorator Class =================
class UUIDString(types.TypeDecorator):
    impl = types.String
    cache_ok = True

    def process_bind_param(self, value, _):
        if value is not None:
            try:
                UUID(str(value))
            except ValueError:
                raise ValueError(f"Invalid UUID: {value!r}")
        return value


# ================= Timezone Decorator Class =================
TIMEZONE = ZoneInfo(DEFAULT_TIMEZONE)


class TimezoneDateTime(types.TypeDecorator):
    impl = types.DateTime
    cache_ok = True

    def process_result_value(self, value, _):
        if value is not None:
            return value.replace(tzinfo=timezone.utc).astimezone(TIMEZONE)


# ================= Miner - Editor Agent Contract =================
class ContractStatus(str, Enum):
    AWAITING_REVIEW = "awaiting_review"
    CHOSEN = "chosen"
    REREVIEW = "rereview"
    CANCELLED = "cancelled"


class TopicQueueSchema(Base):
    __tablename__ = "topic_queue"

    _id: Mapped[str] = mapped_column(
        UUIDString, primary_key=True, default=lambda: str(uuid4())
    )
    proposed_topic: Mapped[str] = mapped_column()
    evidence_summary: Mapped[str] = mapped_column()
    sources: Mapped[Dict[str, Any]] = mapped_column(types.JSON)
    status: Mapped[ContractStatus] = mapped_column(
        types.Enum(ContractStatus, native_enum=False),
        default=ContractStatus.AWAITING_REVIEW,
    )
    rundown_count: Mapped[int] = mapped_column(default=0)
    editor_notes: Mapped[str] = mapped_column(nullable=True, default=None)
    created_at: Mapped[datetime] = mapped_column(
        TimezoneDateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        TimezoneDateTime, server_default=func.now(), onupdate=func.now()
    )


# ================= Editor - Writer Tasks =================
class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    UNDER_REVIEW = "under_review"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class WriterTasksSchema(Base):
    __tablename__ = "writer_tasks"

    _id: Mapped[str] = mapped_column(
        UUIDString, primary_key=True, default=lambda: str(uuid4())
    )
    title: Mapped[str] = mapped_column()
    context: Mapped[str] = mapped_column()
    instructions: Mapped[str] = mapped_column()
    status: Mapped[TaskStatus] = mapped_column(
        types.Enum(TaskStatus, native_enum=False), default=TaskStatus.PENDING
    )
    created_at: Mapped[datetime] = mapped_column(
        TimezoneDateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        TimezoneDateTime, server_default=func.now(), onupdate=func.now()
    )


# ================= Writer Drafts =================
class PostDraftsSchema(Base):
    __tablename__ = "post_drafts"

    _id: Mapped[str] = mapped_column(
        UUIDString, primary_key=True, default=lambda: str(uuid4())
    )
    task_id: Mapped[str] = mapped_column(UUIDString, ForeignKey("writer_tasks._id"))
    content: Mapped[str] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(
        TimezoneDateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        TimezoneDateTime, server_default=func.now(), onupdate=func.now()
    )
