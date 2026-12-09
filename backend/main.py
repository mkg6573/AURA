from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, ConfigDict, field_serializer
from datetime import datetime
from typing import Literal
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from zoneinfo import ZoneInfo
from backend.models.user import User
from backend.models.goal import Goal
from sqlalchemy import func

from backend.database.goal_repository import (
    get_goals,
    get_goal,
    get_goal_tasks,
    get_goal_progress,
    update_goal,
    delete_goal
)
from backend.database.task_repository import (
    save_tasks, get_tasks, update_task_status, delete_task
)
from backend.graph.workflow import aura
from backend.database.user_repository import (
    create_user, get_user_by_email, verify_password
)
from backend.auth.security import create_access_token, get_current_user
from backend.database.outcome_repository import create_outcome, get_outcomes
from backend.agents.reflection import reflect_on_outcomes
from backend.database.experience_repository import create_experience
from backend.rl.learning import learn_from_outcome
from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.user_stats import calculate_success_rate
from backend.database.outcome_repository import should_reflect
from backend.agents.reflection_service import generate_and_save_reflection
from backend.api.calendar_routes import router as calendar_router
from backend.models.task_outcome import TaskOutcome


app = FastAPI(
    title="AURA",
    description="Autonomous Reinforcement Learning-Based Personal AI Agent",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(calendar_router)


class TaskCreate(BaseModel):
    title: str
    description: str | None = None


class GoalRequest(BaseModel):
    user_input: str = Field(
        min_length=1,
        max_length=5000
    )

class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: str
    priority: str

    goal_id: int | None = None
    parent_task_id: int | None = None
    difficulty: str | None = None
    deadline: str | None = None
    available_time: str | None = None
    duration_minutes: int | None = None
    rl_action: str | None = None

    created_at: datetime | None = None
    scheduled_at: datetime | None = None
    completed_at: datetime | None = None


class TaskUpdateResponse(TaskResponse):
    pass



class UserCreate(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class OutcomeRequest(BaseModel):
    result: Literal[
        "completed",
        "failed",
        "skipped"
    ]
    feedback: str | None = None

class GoalUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=255
    )

    description: str | None = None

    deadline: str | None = Field(
        default=None,
        max_length=100
    )

    available_time: str | None = Field(
        default=None,
        max_length=100
    )

    target: str | None = Field(
        default=None,
        max_length=255
    )

    status: Literal[
        "active",
        "completed",
        "cancelled"
    ] | None = None


class GoalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    description: str | None
    deadline: str | None
    available_time: str | None
    target: str | None
    status: str
    created_at: datetime | None

    @field_serializer("created_at")
    def serialize_created_at(self, value):
        return to_ist(value)


def to_ist(value: datetime | None):
    if value is None:
        return None
    ist = ZoneInfo("Asia/Kolkata")
    if value.tzinfo is None:
        return value.replace(tzinfo=ist)
    return value.astimezone(ist)


def serialize_task(task):
    return {
        **{field: getattr(task, field) for field in (
            "id", "title", "description", "status", "priority",
            "goal_id", "parent_task_id", "difficulty", "deadline",
            "available_time", "duration_minutes", "rl_action"
        )},
        **{field: to_ist(getattr(task, field)) for field in (
            "created_at", "scheduled_at", "completed_at"
        )}
    }


def calculate_reward(result: str) -> float:

    rewards = {
        "completed": 1.0,
        "failed": -1.0,
        "skipped": -0.5
    }

    return rewards[result]


@app.get("/")
def home():
    return {
        "message": "AURA API is running",
        "status": "success"
    }


@app.post("/tasks", response_model=TaskResponse)
def create_task(task: TaskCreate, current_user_id: int = Depends(get_current_user)):
    saved_tasks = save_tasks([{"title": task.title, "description": task.description}], user_id=current_user_id)
    return serialize_task(saved_tasks[0])


@app.get("/tasks", response_model=list[TaskResponse])
def get_all_tasks(
    status: Literal["pending", "in_progress", "completed", "cancelled"] | None = None,
    priority: Literal["low", "medium", "high"] | None = None,
    difficulty: Literal["easy", "medium", "hard"] | None = None,
    goal_id: int | None = None,
    current_user_id: int = Depends(get_current_user)
):
    db = SessionLocal()
    try:
        query = db.query(Task).filter(Task.user_id == current_user_id)
        for column, value in ((Task.status, status), (Task.priority, priority),
                              (Task.difficulty, difficulty), (Task.goal_id, goal_id)):
            if value is not None:
                query = query.filter(column == value)
        return [serialize_task(task) for task in query.order_by(Task.created_at.desc(), Task.id.desc()).all()]
    finally:
        db.close()


@app.patch("/tasks/{task_id}", response_model=TaskUpdateResponse)
def update_task(
    task_id: int,
    status: Literal["pending", "in_progress", "completed", "cancelled"],
    current_user_id: int = Depends(get_current_user)
):
    task = update_task_status(task_id, status, current_user_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return serialize_task(task)


@app.delete("/tasks/{task_id}")
def remove_task(
    task_id: int,
    current_user_id: int = Depends(get_current_user)
):
    result = delete_task(
        task_id,
        current_user_id
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "message": "Task deleted successfully",
        "task_id": task_id
    }


@app.post("/goals")
def create_goal(
    request: GoalRequest,
    current_user_id: int = Depends(get_current_user)
):
    if not request.user_input.strip():
        raise HTTPException(
            status_code=422,
            detail="Goal cannot be empty"
        )

    result = aura.invoke({
        "user_input": request.user_input,
        "user_id": current_user_id,
        "goal": "",
        "deadline": "",
        "available_time": "",
        "target": "",
        "reflection": "",
        "tasks": [],
        "response": ""
    })

    return {
        "goal_id": result["goal_id"],
        "goal": result["goal"],
        "deadline": result["deadline"],
        "available_time": result["available_time"],
        "target": result["target"],
        "tasks": result["tasks"]
    }


@app.post("/users")
def register_user(user: UserCreate):
    new_user = create_user(
        name=user.name,
        email=user.email,
        password=user.password
    )

    return {
        "id": new_user.id,
        "name": new_user.name,
        "email": new_user.email
    }


@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends()
):
    user = get_user_by_email(form_data.username)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(
        form_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(user.id)

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@app.post("/tasks/{task_id}/outcome")
def record_task_outcome(
    task_id: int,
    request: OutcomeRequest,
    current_user_id: int = Depends(get_current_user)
):
    db = SessionLocal()

    try:
        # 1. Get the task belonging to the authenticated user.
        task = db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == current_user_id
        ).first()

        if task is None:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        # 2. Check that an RL action exists for this task.
        action = task.rl_action

        if action is None:
            raise HTTPException(
                status_code=400,
                detail="No RL action found for this task"
            )

        # 3. Check whether an outcome already exists.
        existing_outcome = db.query(TaskOutcome).filter(
            TaskOutcome.user_id == current_user_id,
            TaskOutcome.task_id == task_id
        ).first()

        if existing_outcome is not None:
            raise HTTPException(
                status_code=409,
                detail="An outcome has already been recorded for this task."
            )

        # 4. Use the original RL state when available.
        saved_state = getattr(task, "rl_state", None)

        if saved_state is not None:
            state = saved_state

        else:
            success_rate = calculate_success_rate(current_user_id)

            state = {
                "task_id": task.id,
                "task_title": task.title,
                "priority": task.priority,
                "status": task.status,
                "deadline": task.deadline,
                "available_time": task.available_time,
                "success_rate": success_rate,
                "difficulty": task.difficulty
            }

        # 5. Calculate the reward.
        reward = calculate_reward(request.result)

        # 6. Create the outcome using the shared database session.
        outcome = create_outcome(
            user_id=current_user_id,
            task_id=task_id,
            result=request.result,
            feedback=request.feedback,
            reward=reward,
            completed_at=(
                datetime.now(ZoneInfo("Asia/Kolkata"))
                if request.result == "completed"
                else None
            ),
            db=db
        )

        if outcome is None:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        # Ensure the outcome has a database-generated ID.
        db.flush()

        print(f"[DEBUG] Outcome ID after flush: {outcome.id}")

        # 7. Update task status using the same session.
        if request.result == "completed":
            updated_task = update_task_status(
                task_id=task_id,
                status="completed",
                user_id=current_user_id,
                db=db
            )

        elif request.result == "failed":
            updated_task = update_task_status(
                task_id=task_id,
                status="cancelled",
                user_id=current_user_id,
                db=db
            )

        else:
            updated_task = task

        if updated_task is None:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        # 8. Record the RL experience.
        print(f"[DEBUG] Outcome ID before learning: {outcome.id}")

        experience = learn_from_outcome(
            user_id=current_user_id,
            task_id=task_id,
            state=state,
            action=action,
            reward=reward,
            outcome_id=outcome.id,
            db=db
        )

        # Flush experience to obtain its database-generated ID.
        db.flush()

        print(
            f"[DEBUG] Experience ID after flush: {experience.id}"
        )

        print(
            f"[DEBUG] Experience outcome_id after flush: "
            f"{getattr(experience, 'outcome_id', None)}"
        )

        # 9. Commit outcome, task update, and experience together.
        db.commit()

        # Refresh objects to retrieve database-generated fields.
        db.refresh(outcome)
        db.refresh(experience)

    except HTTPException:
        db.rollback()
        raise

    except ValueError as e:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail=str(e)
        ) from e

    except IntegrityError as e:
        db.rollback()

        constraint_name = getattr(
            getattr(e.orig, "diag", None),
            "constraint_name",
            None
        )

        error_message = str(e.orig).lower()

        is_duplicate_outcome = (
            constraint_name == "uq_task_outcomes_user_task"
            or (
                "unique constraint failed" in error_message
                and "task_outcomes.user_id" in error_message
                and "task_outcomes.task_id" in error_message
            )
            or (
                "duplicate key value violates unique constraint"
                in error_message
                and "uq_task_outcomes_user_task" in error_message
            )
        )

        if is_duplicate_outcome:
            raise HTTPException(
                status_code=409,
                detail="An outcome has already been recorded for this task."
            ) from e

        raise

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

    # 10. Generate reflection after successful transaction.
    reflection = None

    try:
        if should_reflect(
            user_id=current_user_id,
            interval=5
        ):
            reflection = generate_and_save_reflection(
                user_id=current_user_id
            )

    except Exception:
        import logging

        logging.exception(
            "Reflection generation failed for user_id=%s",
            current_user_id
        )

    # 11. Return outcome and RL learning information.
    return {
        "id": outcome.id,
        "task_id": outcome.task_id,
        "result": outcome.result,
        "feedback": outcome.feedback,
        "reward": outcome.reward,
        "completed_at": to_ist(outcome.completed_at),
        "rl_action": action,
        "rl_state": state,
        "experience_id": experience.id,
        "reflection": (
            {
                "id": reflection.id,
                "summary": reflection.summary,
                "recommendation": reflection.recommendation
            }
            if reflection is not None
            else None
        )
    }


@app.get("/outcomes")
def get_my_outcomes(
    current_user_id: int = Depends(get_current_user)
):
    outcomes = get_outcomes(current_user_id)

    return [
        {
            "id": outcome.id,
            "task_id": outcome.task_id,
            "result": outcome.result,
            "feedback": outcome.feedback,
            "reward": outcome.reward,
            "completed_at": to_ist(outcome.completed_at),
            "created_at": to_ist(outcome.created_at)
        }
        for outcome in outcomes
    ]


@app.get("/reflection")
def get_reflection(
    current_user_id: int = Depends(get_current_user)
):
    outcomes = get_outcomes(current_user_id)

    if not outcomes:
        return {
            "message": "No task outcomes available yet."
        }

    outcome_data = [
        {
            "task_id": outcome.task_id,
            "result": outcome.result,
            "feedback": outcome.feedback,
            "reward": outcome.reward
        }
        for outcome in outcomes
    ]

    reflection = reflect_on_outcomes(outcome_data)

    return {
        "summary": reflection.summary,
        "strengths": reflection.strengths,
        "weaknesses": reflection.weaknesses,
        "recommendation": reflection.recommendation
    }

# -------------------------
# Get All Goals
# -------------------------
@app.get("/goals", response_model=list[GoalResponse])
def get_my_goals(
    current_user_id: int = Depends(get_current_user)
):
    return get_goals(current_user_id)


# -------------------------
# Get Specific Goal
# -------------------------
@app.get("/goals/{goal_id}", response_model=GoalResponse)
def get_single_goal(
    goal_id: int,
    current_user_id: int = Depends(get_current_user)
):
    goal = get_goal(goal_id, current_user_id)

    if goal is None:
        raise HTTPException(
            status_code=404,
            detail="Goal not found"
        )

    return goal


# -------------------------
# Update Goal
# -------------------------
@app.patch("/goals/{goal_id}", response_model=GoalResponse)
def modify_goal(
    goal_id: int,
    request: GoalUpdate,
    current_user_id: int = Depends(get_current_user)
):
    updates = request.model_dump(
        exclude_unset=True
    )

    try:
        goal = update_goal(
            goal_id=goal_id,
            user_id=current_user_id,
            updates=updates
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    if goal is None:
        raise HTTPException(
            status_code=404,
            detail="Goal not found"
        )

    return goal


# -------------------------
# Delete Goal
# -------------------------
@app.delete("/goals/{goal_id}")
def remove_goal(
    goal_id: int,
    current_user_id: int = Depends(get_current_user)
):
    deleted = delete_goal(
        goal_id,
        current_user_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Goal not found"
        )

    return {
        "message": "Goal deleted successfully",
        "goal_id": goal_id
    }


# -------------------------
# Get Goal Tasks
# -------------------------
@app.get("/goals/{goal_id}/tasks")
def get_tasks_for_goal(goal_id: int, current_user_id: int = Depends(get_current_user)):
    tasks = get_goal_tasks(goal_id, current_user_id)
    if tasks is None:
        raise HTTPException(status_code=404, detail="Goal not found")
    return [serialize_task(task) for task in tasks]


# -------------------------
# Goal Progress
# -------------------------
@app.get("/goals/{goal_id}/progress")
def goal_progress(
    goal_id: int,
    current_user_id: int = Depends(get_current_user)
):
    progress = get_goal_progress(
        goal_id,
        current_user_id
    )

    if progress is None:
        raise HTTPException(
            status_code=404,
            detail="Goal not found"
        )

    return progress

@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_single_task(task_id: int, current_user_id: int = Depends(get_current_user)):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user_id).first()
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return serialize_task(task)
    finally:
        db.close()


@app.get("/dashboard/stats")
def dashboard_stats(current_user_id: int = Depends(get_current_user)):
    db = SessionLocal()
    try:
        tasks = dict(db.query(Task.status, func.count(Task.id)).filter(Task.user_id == current_user_id).group_by(Task.status).all())
        goals = dict(db.query(Goal.status, func.count(Goal.id)).filter(Goal.user_id == current_user_id).group_by(Goal.status).all())
        total = sum(tasks.values())
        completed = tasks.get("completed", 0)
        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "pending_tasks": tasks.get("pending", 0),
            "in_progress_tasks": tasks.get("in_progress", 0),
            "cancelled_tasks": tasks.get("cancelled", 0),
            "completion_rate": round(completed / total * 100, 2) if total else 0.0,
            "total_goals": sum(goals.values()),
            "active_goals": goals.get("active", 0),
            "completed_goals": goals.get("completed", 0),
            "cancelled_goals": goals.get("cancelled", 0)
        }
    finally:
        db.close()


@app.get("/analytics/rl")
def rl_analytics(current_user_id: int = Depends(get_current_user)):
    db = SessionLocal()
    try:
        outcomes = db.query(TaskOutcome).filter(TaskOutcome.user_id == current_user_id).order_by(TaskOutcome.created_at.asc(), TaskOutcome.id.asc()).all()
        total = len(outcomes)
        completed = sum(o.result == "completed" for o in outcomes)
        cumulative = 0.0
        history = []
        for outcome in outcomes:
            reward = float(outcome.reward or 0)
            cumulative += reward
            history.append({"outcome_id": outcome.id, "task_id": outcome.task_id,
                            "result": outcome.result, "reward": reward,
                            "cumulative_reward": round(cumulative, 3),
                            "created_at": to_ist(outcome.created_at)})
        actions = dict(db.query(Task.rl_action, func.count(Task.id)).filter(Task.user_id == current_user_id, Task.rl_action.isnot(None)).group_by(Task.rl_action).all())
        return {
            "total_outcomes": total,
            "completed": completed,
            "failed": sum(o.result == "failed" for o in outcomes),
            "skipped": sum(o.result == "skipped" for o in outcomes),
            "success_rate": round(completed / total * 100, 2) if total else 0.0,
            "total_reward": round(cumulative, 3),
            "average_reward": round(cumulative / total, 3) if total else 0.0,
            "action_distribution": actions,
            "reward_history": history
        }
    finally:
        db.close()


@app.get("/users/me")
def get_my_profile(current_user_id: int = Depends(get_current_user)):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == current_user_id).first()
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        return {"id": user.id, "name": user.name, "email": user.email, "timezone": "Asia/Kolkata"}
    finally:
        db.close()
