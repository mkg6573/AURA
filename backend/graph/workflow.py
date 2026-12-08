from datetime import timedelta
from typing import TypedDict
from zoneinfo import ZoneInfo

from langgraph.graph import END, START, StateGraph
from sqlalchemy import select

from backend.agents.goal_analyzer import analyze_goal
from backend.agents.planner import create_plan
from backend.database.connection import SessionLocal
from backend.database.experience_repository import get_experiences
from backend.database.reflection_repository import get_latest_reflection
from backend.database.task_repository import add_tasks
from backend.models.user import User
from backend.rl.action_executor import execute_action
from backend.rl.decision import decide_with_history
from backend.rl.rewards import average_action_rewards
from backend.rl.state import build_task_state
from backend.rl.user_stats import calculate_success_rate


class AuraState(TypedDict, total=False):
    user_input: str
    user_id: int
    goal: str
    deadline: str
    available_time: str
    target: str
    reflection: str
    tasks: list
    success_rate: float
    experience_count: int
    learned_rewards: dict
    response: str


def goal_node(state: AuraState):
    result = analyze_goal(state["user_input"])
    return {
        "goal": result.goal,
        "deadline": result.deadline,
        "available_time": result.available_time,
        "target": result.target,
    }


def reflection_node(state: AuraState):
    reflection = get_latest_reflection(user_id=state["user_id"])
    if reflection is None:
        return {"reflection": ""}

    return {"reflection": (
        f"Summary:\n{reflection.summary}\n\n"
        f"Strengths:\n{reflection.strengths}\n\n"
        f"Weaknesses:\n{reflection.weaknesses}\n\n"
        f"Recommendation:\n{reflection.recommendation}"
    )}


def planner_node(state: AuraState):
    plan = create_plan(
        goal=state["goal"],
        deadline=state["deadline"],
        available_time=state["available_time"],
        target=state["target"],
        reflection=state["reflection"],
    )
    return {"tasks": [
        {
            "title": task.title,
            "description": task.description,
            "difficulty": task.difficulty,
            "deadline": state["deadline"],
            "available_time": state["available_time"],
        }
        for task in plan.tasks
    ]}


def rl_node(state: AuraState):
    # Use one learning history for every decision in this plan.
    user_id = state["user_id"]
    experiences = get_experiences(user_id)
    return {
        "success_rate": calculate_success_rate(user_id),
        "experience_count": len(experiences),
        "learned_rewards": average_action_rewards(experiences),
    }


def execution_node(state: AuraState):
    user_id = state["user_id"]
    executed_tasks = []
    last_scheduled_at = None

    # A goal becomes visible only after all tasks and actions have succeeded.
    with SessionLocal.begin() as db:
        # Serialize scheduling for concurrent PostgreSQL requests from the same user.
        db.execute(select(User.id).where(User.id == user_id).with_for_update()).first()
        tasks = add_tasks(state["tasks"], user_id, db)
        for task in tasks:
            task.rl_state = build_task_state(
                task, task.available_time, state["success_rate"], task.difficulty
            )
            decision = decide_with_history(
                task.rl_state, state["learned_rewards"], state["experience_count"]
            )
            task.rl_action = decision["action"]
            result = execute_action(
                task=task,
                action=task.rl_action,
                user_id=user_id,
                last_scheduled_at=last_scheduled_at,
                db=db,
            )
            scheduled_at = result.get("scheduled_at")
            if scheduled_at is not None:
                if scheduled_at.tzinfo is None:
                    scheduled_at = scheduled_at.replace(tzinfo=ZoneInfo("Asia/Kolkata"))
                last_scheduled_at = scheduled_at + timedelta(minutes=task.duration_minutes or 60)

            executed_tasks.append({
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "difficulty": task.difficulty,
                "available_time": task.available_time,
                "deadline": task.deadline,
                "rl_action": task.rl_action,
                "state": task.rl_state,
                "state_key": decision["state_key"],
                "action_rewards": decision["action_rewards"],
                "execution_result": result["message"],
                "scheduled_at": str(scheduled_at) if scheduled_at is not None else None,
                "duration_minutes": task.duration_minutes,
                "subtasks": result.get("subtasks", []),
            })
    return {"tasks": executed_tasks}


graph = StateGraph(AuraState)
graph.add_node("goal_analyzer", goal_node)
graph.add_node("reflection", reflection_node)
graph.add_node("planner", planner_node)
graph.add_node("rl", rl_node)
graph.add_node("execution", execution_node)
graph.add_edge(START, "goal_analyzer")
graph.add_edge("goal_analyzer", "reflection")
graph.add_edge("reflection", "planner")
graph.add_edge("planner", "rl")
graph.add_edge("rl", "execution")
graph.add_edge("execution", END)
aura = graph.compile()
