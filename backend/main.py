from fastapi import FastAPI,HTTPException,Depends
from pydantic import BaseModel
from datetime import datetime,timezone
from typing import Literal
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError


from backend.database.task_repository import (save_tasks,get_tasks,update_task_status,delete_task)
from backend.graph.workflow import aura
from backend.database.user_repository import create_user,get_user_by_email,verify_password
from backend.auth.security import create_access_token
from backend.auth.security import get_current_user
from backend.database.outcome_repository import (create_outcome,get_outcomes)
from backend.agents.reflection import reflect_on_outcomes
from backend.database.experience_repository import create_experience
from backend.rl.learning import learn_from_outcome
from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.user_stats import calculate_success_rate
from backend.database.outcome_repository import should_reflect
from backend.agents.reflection_service import generate_and_save_reflection
from backend.models.task_outcome import TaskOutcome


app = FastAPI(
    title="AURA",
    description="Autonomous Reinforcement Learning-Based Personal AI Agent",
    version="1.0.0"
)

class TaskCreate(BaseModel):
    title:str
    description:str| None = None

class GoalRequest(BaseModel):
    user_input:str

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    status: str
    priority: str

class TaskUpdateResponse(TaskResponse):
    completed_at: datetime | None


class UserCreate(BaseModel):
    name:str
    email:str
    password:str

class LoginRequest(BaseModel):
    email:str
    password:str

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
    return{
        "message":"AURA API is running",
        "status":"success"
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

    saved_task = saved_tasks[0]

    return {
        "id": saved_task.id,
        "title": saved_task.title,
        "description": saved_task.description,
        "status": saved_task.status,
        "priority": saved_task.priority
    }


@app.get("/tasks",response_model=list[TaskResponse])
def get_all_tasks(
    current_user_id:int=Depends(get_current_user)
):
    
    tasks = get_tasks(current_user_id)
    return [
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority
        }
        for task in tasks
    ]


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

    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "priority": task.priority,
        "completed_at": task.completed_at
    }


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
    request:GoalRequest,
    current_user_id = Depends(get_current_user)
    ):
    result = aura.invoke({
        "user_input": request.user_input,
        "user_id":current_user_id,
        "goal": "",
        "deadline": "",
        "available_time": "",
        "target": "",
        "tasks": [],
        "response": ""
    })

    return {
        "goal": result["goal"],
        "deadline": result["deadline"],
        "available_time": result["available_time"],
        "target": result["target"],
        "tasks": result["tasks"]
    }


@app.post("/users")
def register_user(user:UserCreate):
    new_user = create_user(
        name = user.name,
        email = user.email,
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
        # getattr() safely handles older tasks and mock objects
        # that do not have an rl_state attribute.
        saved_state = getattr(task, "rl_state", None)

        if saved_state is not None:
            state = saved_state

        else:
            # Fallback for older tasks without a saved RL state.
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

        # 5. Calculate the reward for the submitted outcome.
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

        # 7. Update the task status using the same session.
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
            # A skipped task remains unchanged.
            updated_task = task

        if updated_task is None:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        # 8. Record the RL experience using the same session.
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

        print(f"[DEBUG] Experience ID: {experience.id}")
        print(f"[DEBUG] Experience outcome_id: {experience.outcome_id}")

        # 9. Commit the outcome, task update, and experience together.
        db.commit()

        # Refresh objects to retrieve database-generated fields.
        db.refresh(outcome)
        db.refresh(experience)

    except HTTPException:
        # Roll back changes for HTTP errors.
        db.rollback()
        raise

    except ValueError as e:
        # Handle application-level validation errors.
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail=str(e)
        ) from e

    except IntegrityError as e:
        # Roll back the transaction after an integrity error.
        db.rollback()

        # PostgreSQL exposes the constraint name through diag.
        constraint_name = getattr(
            getattr(e.orig, "diag", None),
            "constraint_name",
            None
        )

        # SQLite and some other drivers expose the error differently.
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

        # Do not misclassify unrelated database errors.
        raise

    except Exception:
        # Roll back all uncommitted changes for unexpected errors.
        db.rollback()
        raise

    finally:
        # Always close the database session.
        db.close()

    # 10. Generate reflection after the transaction succeeds.
    # Reflection failure must not undo a successful outcome transaction.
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

    # 11. Return the outcome and RL learning information.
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