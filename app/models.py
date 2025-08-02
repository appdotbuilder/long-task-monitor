from sqlmodel import SQLModel, Field, Column, JSON
from datetime import datetime
from typing import Optional, Dict, Any
from decimal import Decimal
from enum import Enum


class TaskStatus(str, Enum):
    """Task status enumeration."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskType(str, Enum):
    """Task type enumeration for different durations."""

    SHORT = "short"  # 1 minute
    MEDIUM = "medium"  # 5 minutes
    LONG = "long"  # 50 minutes


# Persistent models (stored in database)
class Task(SQLModel, table=True):
    """Task model for monitoring long-running tasks."""

    __tablename__ = "tasks"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=200, description="Human-readable task name")
    task_type: TaskType = Field(description="Type of task (short/medium/long)")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="Current task status")

    # Timing fields
    created_at: datetime = Field(default_factory=datetime.utcnow, description="When task was created")
    started_at: Optional[datetime] = Field(default=None, description="When task execution started")
    completed_at: Optional[datetime] = Field(default=None, description="When task execution completed")
    duration_seconds: Optional[int] = Field(default=None, description="Total execution time in seconds")
    expected_duration_seconds: int = Field(description="Expected duration in seconds")

    # Progress and error tracking
    progress_percentage: Decimal = Field(default=Decimal("0"), description="Progress percentage (0-100)")
    error_message: Optional[str] = Field(default=None, max_length=1000, description="Error message if task failed")

    # Additional data
    extra_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON), description="Additional task data")


# Non-persistent schemas (for validation, forms, API requests/responses)
class TaskCreate(SQLModel, table=False):
    """Schema for creating a new task."""

    name: str = Field(max_length=200, description="Human-readable task name")
    task_type: TaskType = Field(description="Type of task (short/medium/long)")
    extra_data: Dict[str, Any] = Field(default={}, description="Additional task data")


class TaskUpdate(SQLModel, table=False):
    """Schema for updating an existing task."""

    name: Optional[str] = Field(default=None, max_length=200)
    status: Optional[TaskStatus] = Field(default=None)
    started_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    duration_seconds: Optional[int] = Field(default=None)
    progress_percentage: Optional[Decimal] = Field(default=None)
    error_message: Optional[str] = Field(default=None, max_length=1000)
    extra_data: Optional[Dict[str, Any]] = Field(default=None)


class TaskResponse(SQLModel, table=False):
    """Schema for API responses containing task data."""

    id: int
    name: str
    task_type: TaskType
    status: TaskStatus
    created_at: str  # ISO format datetime string
    started_at: Optional[str] = None  # ISO format datetime string
    completed_at: Optional[str] = None  # ISO format datetime string
    duration_seconds: Optional[int] = None
    expected_duration_seconds: int
    progress_percentage: Decimal
    error_message: Optional[str] = None
    extra_data: Dict[str, Any]

    @classmethod
    def from_task(cls, task: Task) -> "TaskResponse":
        """Convert a Task model to TaskResponse schema."""
        return cls(
            id=task.id if task.id is not None else 0,
            name=task.name,
            task_type=task.task_type,
            status=task.status,
            created_at=task.created_at.isoformat(),
            started_at=task.started_at.isoformat() if task.started_at else None,
            completed_at=task.completed_at.isoformat() if task.completed_at else None,
            duration_seconds=task.duration_seconds,
            expected_duration_seconds=task.expected_duration_seconds,
            progress_percentage=task.progress_percentage,
            error_message=task.error_message,
            extra_data=task.extra_data,
        )


class TaskStats(SQLModel, table=False):
    """Schema for task statistics."""

    total_tasks: int
    pending_tasks: int
    running_tasks: int
    successful_tasks: int
    failed_tasks: int
    cancelled_tasks: int
    average_duration_seconds: Optional[Decimal] = None
