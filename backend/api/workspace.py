from datetime import datetime, timedelta, timezone
from uuid import uuid4
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_, case, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.agents.workspace_planner import analyze, plan_steps, planner_mode, reflect, session_schedule
from backend.auth.security import get_current_user
from backend.database.connection import SessionLocal
from backend.integrations.google_calendar import calendar_enabled, sync_calendar_event
from backend.models.goal import Goal
from backend.models.google_calendar_connection import GoogleCalendarConnection
from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.schemas.workspace import (
    CalendarEventView, GoalCreate, GoalDetail, GoalInput, GoalSummary, OutcomeView, ReflectionView,
    TaskUpdate, TaskView, WorkspaceConfig,
)

router = APIRouter(prefix="/api/v1", tags=["AURA workspace"])
OPEN_STATUSES = {"planned", "rescheduled"}


def session():
    with SessionLocal() as db:
        yield db


def recent_reflection(db: Session, user_id: int) -> ReflectionView:
    outcomes = db.scalars(
        select(TaskOutcome)
        .join(Task, and_(Task.id == TaskOutcome.task_id, Task.user_id == TaskOutcome.user_id))
        .where(TaskOutcome.user_id == user_id, Task.goal_id.is_not(None),
               TaskOutcome.result != "planned")
        .order_by(TaskOutcome.updated_at.desc(), TaskOutcome.id.desc())
        .limit(12)
    )
    return reflect(list(outcomes))


def owned_goal(db: Session, user_id: int, goal_id: int, *, lock=False) -> Goal:
    query = select(Goal).where(Goal.id == goal_id, Goal.user_id == user_id)
    goal = db.scalar(query.with_for_update() if lock else query)
    if goal is None:
        raise HTTPException(404, "Goal not found.")
    return goal


def owned_task(db: Session, goal: Goal, task_id: int) -> Task:
    task = db.scalar(select(Task).where(Task.id == task_id, Task.goal_id == goal.id))
    if task is None:
        raise HTTPException(404, "Task not found.")
    return task


def view_task(task: Task, outcome: TaskOutcome | None) -> TaskView:
    return TaskView(
        id=task.id, title=task.title, description=task.description, difficulty=task.difficulty,
        status=task.status, scheduled_at=task.scheduled_at, duration_minutes=task.duration_minutes,
        outcome=OutcomeView.model_validate(outcome) if outcome else None,
    )


def detail(db: Session, goal: Goal) -> GoalDetail:
    rows = db.execute(
        select(Task, TaskOutcome)
        .outerjoin(TaskOutcome, and_(TaskOutcome.task_id == Task.id, TaskOutcome.user_id == Task.user_id))
        .where(Task.goal_id == goal.id)
        .order_by(Task.scheduled_at, Task.plan_order)
    )
    tasks = [view_task(task, outcome) for task, outcome in rows]
    return GoalDetail(
        **GoalInput.model_validate(goal, from_attributes=True).model_dump(),
        id=goal.id, domain=goal.domain, difficulty=goal.difficulty, plan_note=goal.plan_note,
        created_at=goal.created_at, task_count=len(tasks), tasks=tasks,
        completed_tasks=sum(task.status == "completed" for task in tasks),
    )


def schedule_plan(db: Session, goal: Goal, inputs: GoalInput, now: datetime, *, is_new=False):
    zone = ZoneInfo(inputs.time_zone)
    if inputs.deadline < now.astimezone(zone).date():
        raise HTTPException(422, "Choose a deadline of today or later.")

    tasks = list(db.scalars(select(Task).where(Task.goal_id == goal.id).order_by(Task.plan_order))) if not is_new else []
    planned = [task for task in tasks if task.status == "planned"]
    reserved = [
        (task.scheduled_at, task.duration_minutes)
        for task in tasks if task.status == "rescheduled"
    ]
    if any(
        (start + timedelta(minutes=length) - timedelta(microseconds=1)).astimezone(zone).date()
        > inputs.deadline for start, length in reserved
    ):
        raise HTTPException(422, "Move rescheduled tasks before bringing the deadline forward.")

    domain, difficulty = analyze(inputs, now)
    reflection = recent_reflection(db, goal.user_id)
    duration = min(inputs.session_minutes, reflection.suggested_minutes or 45)
    try:
        slots = session_schedule(inputs, 5 if is_new else len(planned), duration, now, reserved)
    except ValueError as error:
        raise HTTPException(422, str(error)) from None

    if is_new or (planned and (goal.title, goal.details) != (inputs.title, inputs.details)):
        steps = plan_steps(inputs, domain, duration, reflection)
        if is_new:
            planned = [
                Task(user_id=goal.user_id, goal_id=goal.id, plan_order=index,
                     status="planned", priority="medium")
                for index in range(len(steps))
            ]
            db.add_all(planned)
        for task in planned:
            step = steps[task.plan_order]
            task.title = step.title
            task.description = step.description
            task.difficulty = step.difficulty

    for field, value in inputs.model_dump().items():
        setattr(goal, field, value)
    goal.domain = domain
    goal.difficulty = difficulty
    if planned:
        if reflection.suggested_minutes and duration < inputs.session_minutes:
            goal.plan_note = f"Your recent outcomes capped planned sessions at {duration} minutes."
        elif reflection.suggested_minutes:
            goal.plan_note = f"Your recent outcomes and preferences suggest sessions of up to {duration} minutes."
        else:
            goal.plan_note = f"This plan schedules up to {duration} minutes per session."
        for task, (scheduled_at, actual_duration) in zip(planned, slots, strict=True):
            task.scheduled_at = scheduled_at
            task.duration_minutes = actual_duration
            task.deadline = inputs.deadline.isoformat()
            task.available_time = f"{inputs.session_minutes} minutes per session"


@router.get("/config", response_model=WorkspaceConfig)
def config():
    return WorkspaceConfig(planner=planner_mode(), calendar_enabled=calendar_enabled())


@router.get("/goals", response_model=list[GoalSummary])
def list_goals(user_id: int = Depends(get_current_user), db: Session = Depends(session)):
    totals = (
        select(Task.goal_id, func.count().label("task_count"),
               func.sum(case((Task.status == "completed", 1), else_=0)).label("completed_tasks"))
        .where(Task.user_id == user_id, Task.goal_id.is_not(None))
        .group_by(Task.goal_id)
        .subquery()
    )
    rows = db.execute(
        select(Goal, totals.c.task_count, totals.c.completed_tasks)
        .outerjoin(totals, Goal.id == totals.c.goal_id)
        .where(Goal.user_id == user_id)
        .order_by(Goal.id.desc())
    )
    return [
        GoalSummary(
            **GoalInput.model_validate(goal, from_attributes=True).model_dump(),
            id=goal.id, domain=goal.domain, difficulty=goal.difficulty, plan_note=goal.plan_note,
            created_at=goal.created_at, task_count=count or 0, completed_tasks=completed or 0,
        )
        for goal, count, completed in rows
    ]


@router.post("/goals", response_model=GoalDetail, status_code=201)
def create_goal(request: GoalCreate, user_id: int = Depends(get_current_user),
                db: Session = Depends(session)):
    inputs = GoalInput.model_validate(request.model_dump(exclude={"request_id"}))
    goal = Goal(**inputs.model_dump(), user_id=user_id, request_id=request.request_id,
                domain="General", difficulty="medium", plan_note="")
    db.add(goal)
    try:
        # Reserve the request ID before planning. The goal and its tasks commit together.
        db.flush()
    except IntegrityError:
        db.rollback()
        if request.request_id is not None:
            existing = db.scalar(select(Goal).where(
                Goal.user_id == user_id, Goal.request_id == request.request_id
            ))
            if existing is not None:
                return detail(db, existing)
        raise
    schedule_plan(db, goal, inputs, datetime.now(timezone.utc), is_new=True)
    db.flush()
    result = detail(db, goal)
    db.commit()
    return result


@router.get("/goals/{goal_id}", response_model=GoalDetail)
def get_goal(goal_id: int, user_id: int = Depends(get_current_user), db: Session = Depends(session)):
    return detail(db, owned_goal(db, user_id, goal_id))


@router.put("/goals/{goal_id}", response_model=GoalDetail)
def edit_goal(goal_id: int, inputs: GoalInput, user_id: int = Depends(get_current_user),
              db: Session = Depends(session)):
    goal = owned_goal(db, user_id, goal_id, lock=True)
    if inputs != GoalInput.model_validate(goal, from_attributes=True):
        schedule_plan(db, goal, inputs, datetime.now(timezone.utc))
        db.flush()
    result = detail(db, goal)
    db.commit()
    return result


@router.patch("/goals/{goal_id}/tasks/{task_id}", response_model=TaskView)
def update_task(goal_id: int, task_id: int, update: TaskUpdate,
                user_id: int = Depends(get_current_user), db: Session = Depends(session)):
    goal = owned_goal(db, user_id, goal_id, lock=True)
    task = owned_task(db, goal, task_id)
    now = datetime.now(timezone.utc)
    if update.scheduled_at is not None:
        start = update.scheduled_at.astimezone(timezone.utc)
        end = start + timedelta(minutes=task.duration_minutes)
        if start < now:
            raise HTTPException(422, "Choose a future date and time.")
        if (end - timedelta(microseconds=1)).astimezone(ZoneInfo(goal.time_zone)).date() > goal.deadline:
            raise HTTPException(422, "The session needs to finish by the goal deadline.")
        other_tasks = db.scalars(
            select(Task).where(Task.goal_id == goal_id, Task.id != task_id, Task.status.in_(OPEN_STATUSES))
        )
        if any(start < other.scheduled_at + timedelta(minutes=other.duration_minutes)
               and end > other.scheduled_at for other in other_tasks):
            raise HTTPException(409, "That time overlaps another task in this plan.")
        task.scheduled_at = start

    task.status = update.status
    task.completed_at = (task.completed_at or now) if update.status == "completed" else None
    outcome = db.scalar(select(TaskOutcome).where(TaskOutcome.task_id == task.id, TaskOutcome.user_id == user_id))
    feedback_fields = {"feedback", "session_feedback", "actual_minutes"} & update.model_fields_set
    has_feedback = any(getattr(update, name) is not None for name in feedback_fields)
    if outcome is None and (update.status != "planned" or has_feedback):
        outcome = TaskOutcome(task_id=task.id, user_id=user_id)
        db.add(outcome)
    if outcome is not None:
        outcome.result = update.status
        outcome.completed_at = task.completed_at
        outcome.updated_at = now
        for name in feedback_fields:
            setattr(outcome, name, getattr(update, name))
    db.commit()
    return view_task(task, outcome)


@router.get("/reflection", response_model=ReflectionView)
def get_reflection(user_id: int = Depends(get_current_user), db: Session = Depends(session)):
    return recent_reflection(db, user_id)


@router.post("/goals/{goal_id}/tasks/{task_id}/calendar", response_model=CalendarEventView)
def sync_task(goal_id: int, task_id: int, user_id: int = Depends(get_current_user),
              db: Session = Depends(session)):
    if not calendar_enabled():
        raise HTTPException(503, "Google Calendar has not been configured.")
    goal = owned_goal(db, user_id, goal_id, lock=True)
    task = owned_task(db, goal, task_id)
    connection = db.scalar(select(GoogleCalendarConnection).where(GoogleCalendarConnection.user_id == user_id))
    if connection is None:
        raise HTTPException(409, "Connect Google Calendar first.")
    if task.status not in OPEN_STATUSES:
        raise HTTPException(409, "Only planned and rescheduled tasks can be synced.")
    task.calendar_event_id = task.calendar_event_id or uuid4().hex
    # Save the event ID before calling Google so a retry targets the same event.
    db.commit()
    return CalendarEventView(url=sync_calendar_event(
        connection, task.calendar_event_id, task.title, task.description,
        task.scheduled_at, task.duration_minutes, goal.time_zone,
    ))
