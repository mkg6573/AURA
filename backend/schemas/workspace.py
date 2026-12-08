from datetime import date, datetime, time
from typing import Literal
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator

TaskStatus = Literal["planned", "completed", "partial", "skipped", "rescheduled"]
SessionFeedback = Literal["too_long", "about_right", "more_time"]


class GoalInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    title: str = Field(min_length=3, max_length=140)
    details: str = Field(default="", max_length=2000)
    deadline: date
    time_zone: str = Field(default="UTC", max_length=64)
    preferred_time: time = time(18)
    session_minutes: int = Field(default=45, ge=10, le=120)

    @field_validator("time_zone")
    @classmethod
    def existing_time_zone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("Select a valid time zone.") from None
        return value

    @field_validator("preferred_time")
    @classmethod
    def local_time_only(cls, value: time) -> time:
        if value.tzinfo is not None or value.second or value.microsecond:
            raise ValueError("Use a local time in hours and minutes.")
        return value


class GoalCreate(GoalInput):
    request_id: UUID | None = None


class GoalSummary(GoalInput):
    model_config = ConfigDict(from_attributes=True)

    id: int
    domain: str
    difficulty: str
    plan_note: str
    created_at: datetime
    completed_tasks: int
    task_count: int


class TaskUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    status: TaskStatus
    scheduled_at: AwareDatetime | None = None
    feedback: str | None = Field(default=None, max_length=1000)
    session_feedback: SessionFeedback | None = None
    actual_minutes: int | None = Field(default=None, ge=0, le=1440)

    @model_validator(mode="after")
    def schedule_matches_status(self):
        if (self.scheduled_at is not None) != (self.status == "rescheduled"):
            raise ValueError("Provide a new date and time when rescheduling a task.")
        return self


class OutcomeView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    result: TaskStatus
    feedback: str | None
    session_feedback: SessionFeedback | None
    actual_minutes: int | None
    updated_at: datetime


class TaskView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    difficulty: str
    status: TaskStatus
    scheduled_at: datetime
    duration_minutes: int
    outcome: OutcomeView | None


class GoalDetail(GoalSummary):
    tasks: list[TaskView]


class ReflectionView(BaseModel):
    observed_tasks: int
    completed: int
    partial: int
    skipped: int
    rescheduled: int
    suggested_minutes: int | None
    summary: str
    recommendation: str


class WorkspaceConfig(BaseModel):
    planner: Literal["mock", "groq"]
    calendar_enabled: bool


class CalendarEventView(BaseModel):
    url: str
