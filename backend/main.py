from fastapi import FastAPI,HTTPException,Depends
from pydantic import BaseModel
from datetime import datetime
from typing import Literal
from fastapi.security import OAuth2PasswordRequestForm

from backend.database.task_repository import (save_tasks,get_tasks,update_task_status,delete_task)
from backend.graph.workflow import aura
from backend.database.user_repository import create_user,get_user_by_email,verify_password
from backend.auth.security import create_access_token
from backend.auth.security import get_current_user
from backend.database.outcome_repository import (create_outcome,get_outcomes)
from backend.agents.reflection import reflect_on_outcomes
from backend.database.experience_repository import create_experience
from backend.rl.learning import learn_from_outcome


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

@app.post("/tasks",response_model=TaskResponse)
def create_task(task: TaskCreate):

    saved_tasks = save_tasks([{
        "title": task.title,
        "description": task.description
    }])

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
    reward = calculate_reward(request.result)

    outcome = create_outcome(
        user_id=current_user_id,
        task_id=task_id,
        result=request.result,
        feedback=request.feedback,
        reward=reward,
        completed_at=datetime.now()
        if request.result == "completed"
        else None
    )

    if outcome is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    # Temporary state
    state = {
        "task_id": task_id,
        "result": request.result
    }

    # Temporary action
    action = "schedule_task"

    # Learn from the actual outcome
    experience = learn_from_outcome(
        user_id=current_user_id,
        task_id=task_id,
        state=state,
        action=action,
        result=request.result
    )

    return {
        "id": outcome.id,
        "task_id": outcome.task_id,
        "result": outcome.result,
        "feedback": outcome.feedback,
        "reward": outcome.reward,
        "completed_at": outcome.completed_at,
        "experience_id": experience.id
    }


@app.get("/outcomes")
def get_my_outcomes(
    current_user_id:int =Depends(get_current_user)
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