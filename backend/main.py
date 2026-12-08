import os

from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator
from fastapi.responses import JSONResponse
from datetime import datetime, timezone
from typing import Literal
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from backend.database.task_repository import (
    save_tasks, get_tasks, update_task_status, delete_task
)
from backend.graph.workflow import aura
from backend.database.user_repository import (
    create_user, get_user_by_email, verify_password
)
from backend.auth.security import create_access_token, get_current_user, signing_key
from backend.database.outcome_repository import create_outcome, get_outcomes
from backend.agents.llm import ModelUnavailable
from backend.agents.reflection import reflect_on_outcomes
from backend.database.experience_repository import create_experience
from backend.rl.learning import learn_from_outcome
from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.user_stats import calculate_success_rate
from backend.database.outcome_repository import should_reflect
from backend.agents.reflection_service import generate_and_save_reflection
from backend.api.calendar_routes import router as calendar_router
from backend.api.workspace import router as workspace_router
from backend.models.goal import Goal
from backend.models.task_outcome import TaskOutcome


app = FastAPI(
    title="AURA",
    description="Plan goals, track task outcomes, and use feedback to improve your next plan.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        os.getenv("AURA_FRONTEND_URL", "http://127.0.0.1:5173").rstrip("/"),
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(calendar_router)
app.include_router(workspace_router)


@app.exception_handler(SQLAlchemyError)
async def database_error(request, error):
    return JSONResponse(status_code=503, content={"detail": "Database unavailable. Check the connection and migrations."})


@app.exception_handler(RequestValidationError)
async def validation_error(request, error):
    details = [{"loc": issue["loc"], "msg": issue["msg"], "type": issue["type"]} for issue in error.errors()]
    return JSONResponse(status_code=422, content={"detail": details})


@app.get("/health", tags=["Health"])
def health():
    signing_key()
    with SessionLocal() as db:
        db.execute(select(Goal.id, Task.goal_id, TaskOutcome.session_feedback)
                   .select_from(Goal).join(Task, Task.goal_id == Goal.id)
                   .join(TaskOutcome, TaskOutcome.task_id == Task.id).limit(0))
    return {"status": "ok"}


@app.exception_handler(ModelUnavailable)
async def model_unavailable(request, error):
    return JSONResponse(status_code=503, content={"detail": str(error)})


class TaskCreate(BaseModel):
    title: str
    description: str | None = None


class GoalRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    user_input: str = Field(min_length=1)


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: str
    priority: str
    difficulty: str | None
    deadline: str | None
    available_time: str | None
    scheduled_at: datetime | None
    duration_minutes: int | None
    parent_task_id: int | None
    rl_action: str | None


class TaskUpdateResponse(TaskResponse):
    completed_at: datetime | None


class UserCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: SecretStr

    @field_validator("password")
    @classmethod
    def bcrypt_password_length(cls, password: SecretStr) -> SecretStr:
        raw = password.get_secret_value()
        if len(raw) < 8 or len(raw.encode("utf-8")) > 72:
            raise ValueError("Use a password of at least 8 characters and at most 72 UTF-8 bytes.")
        return password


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
def create_task(
    task: TaskCreate,
    current_user_id: int = Depends(get_current_user)
):
    saved_tasks = save_tasks(
        [{
            "title": task.title,
            "description": task.description
        }],
        user_id=current_user_id
    )

    return saved_tasks[0]


@app.get("/tasks", response_model=list[TaskResponse])
def get_all_tasks(
    current_user_id: int = Depends(get_current_user)
):

    return get_tasks(current_user_id)


@app.patch("/tasks/{task_id}", response_model=TaskUpdateResponse)
def update_task(
    task_id: int,
    status: Literal[
        "pending",
        "in_progress",
        "completed",
        "cancelled"
    ],
    current_user_id: int = Depends(get_current_user)
):
    task = update_task_status(
        task_id,
        status,
        current_user_id
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task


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
    current_user_id=Depends(get_current_user)
):
    result = aura.invoke({
        "user_input": request.user_input,
        "user_id": current_user_id,
    })

    return {
        "goal": result["goal"],
        "deadline": result["deadline"],
        "available_time": result["available_time"],
        "target": result["target"],
        "tasks": result["tasks"]
    }


@app.post("/users")
def register_user(user: UserCreate):
    signing_key()
    if get_user_by_email(user.email, case_insensitive=True) is not None:
        raise HTTPException(409, "This email is already registered.")
    try:
        new_user = create_user(
            name=user.name,
            email=user.email.lower(),
            password=user.password.get_secret_value(),
        )
    except IntegrityError:
        raise HTTPException(409, "This email is already registered.") from None

    return {
        "id": new_user.id,
        "name": new_user.name,
        "email": new_user.email
    }


@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends()
):
    signing_key()
    email = form_data.username.strip()
    user = get_user_by_email(email)
    if user is None and email != email.lower():
        user = get_user_by_email(email.lower())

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
        "token_type": "bearer",
        "name": user.name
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
            Task.user_id == current_user_id,
            Task.goal_id.is_(None),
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
                datetime.now(timezone.utc)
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
        "completed_at": outcome.completed_at,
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
            "completed_at": outcome.completed_at,
            "created_at": outcome.created_at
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