from typing import TypedDict
from langgraph.graph import StateGraph, START, END

from backend.agents.goal_analyzer import analyze_goal
from backend.agents.planner import create_plan
from backend.database.task_repository import save_tasks
from backend.rl.agent import choose_task_action
from backend.rl.user_stats import calculate_success_rate
from backend.rl.state import build_task_state
from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.action_executor import execute_action
from backend.database.reflection_repository import get_latest_reflection


# AURA State
class AuraState(TypedDict):
    user_input: str
    user_id: int
    goal: str
    deadline: str
    available_time: str
    target: str
    reflection: str
    tasks: list
    response: str

# -------------------------
# Goal Analyzer Node
# -------------------------
def goal_node(state: AuraState):

    result = analyze_goal(state["user_input"])

    return {
        "goal": result.goal,
        "deadline": result.deadline,
        "available_time": result.available_time,
        "target": result.target
    }

def reflection_node(state: AuraState):

    reflection = get_latest_reflection(
        user_id=state["user_id"]
    )

    if reflection is None:
        return {
            "reflection": ""
        }

    reflection_text = f"""
Summary:
{reflection.summary}

Strengths:
{reflection.strengths}

Weaknesses:
{reflection.weaknesses}

Recommendation:
{reflection.recommendation}
"""

    return {
        "reflection": reflection_text
    }


# -------------------------
# Planner Node
# -------------------------
def planner_node(state:AuraState):

    plan = create_plan(
        goal=state["goal"],
        deadline=state["deadline"],
        available_time=state["available_time"],
        target=state["target"],
        reflection=state["reflection"]
    )

    tasks = [
        {
            "title":task.title,
            "description":task.description,
            "difficulty": task.difficulty,
            "available_time": state["available_time"]
        }
        for task in plan.tasks
    ]

    print("\n===== PLANNER TASKS =====")

    for task in tasks:
        print(
            task["title"],
            "| difficulty:",
            task["difficulty"]
        )

    # save tasks to database(neon)
    saved_tasks = save_tasks(tasks,user_id=state["user_id"])

    return {
        "tasks": [
            {
                "id":task.id,
                "title":task.title,
                "description":task.description,
                "difficulty": task.difficulty,
                "available_time": task.available_time
            }
            for task in saved_tasks
        ]
    }


# -------------------------
# RL Decision Node
# -------------------------

def rl_node(state):
    db = SessionLocal()

    try:
        updated_tasks = []

        for task_data in state["tasks"]:

            task = db.query(Task).filter(
                Task.id == task_data["id"],
                Task.user_id == state["user_id"]
            ).first()

            if task is None:
                continue

            print(
                "RL reading:",
                task.title,
                "| difficulty:",
                task.difficulty
            )

            decision = choose_task_action(
                user_id=state["user_id"],
                task=task,
                available_time=state["available_time"],
                difficulty=task.difficulty
            )

            print(
                "RL state:",
                task.title,
                "| difficulty:", task.difficulty,
                "| state_key:", decision["state_key"]
            )

            updated_tasks.append({
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "difficulty": task.difficulty,
                "available_time": task.available_time,
                "rl_action": decision["action"],
                "state": decision["state"],
                "state_key": decision["state_key"],
                "action_rewards": decision["action_rewards"]
            })

        return {
            "tasks": updated_tasks
        }

    finally:
        db.close()


# -------------------------
# Action Execution Node
# -------------------------
def execution_node(state: AuraState):

    executed_tasks = []

    # Tracks the end of the most recently scheduled task.
    last_scheduled_at = None
    last_duration_minutes = 60

    db = SessionLocal()

    try:
        for task_data in state["tasks"]:

            task = db.query(Task).filter(
                Task.id == task_data["id"],
                Task.user_id == state["user_id"]
            ).first()

            if task is None:
                continue

            action = task_data["rl_action"]

            print(
                "Executing:",
                task.title,
                "| action:",
                action
            )

            result = execute_action(
                task=task,
                action=action,
                user_id=state["user_id"],
                last_scheduled_at=last_scheduled_at
            )

            scheduled_at = result.get("scheduled_at")

            # If scheduling succeeded, track the task's end time.
            if scheduled_at is not None:

                duration_minutes = (
                    task.duration_minutes or 60
                )

                if scheduled_at.tzinfo is None:
                    from zoneinfo import ZoneInfo

                    scheduled_at = scheduled_at.replace(
                        tzinfo=ZoneInfo("Asia/Kolkata")
                    )

                from datetime import timedelta

                last_scheduled_at = (
                    scheduled_at
                    + timedelta(minutes=duration_minutes)
                )

                last_duration_minutes = duration_minutes

            executed_tasks.append({
                **task_data,
                "execution_result": result["message"],
                "scheduled_at": (
                    str(result["scheduled_at"])
                    if result.get("scheduled_at") is not None
                    else None
                )
            })

            print(
                "Execution result:",
                result["message"]
            )

    finally:
        db.close()

    return {
        "tasks": executed_tasks
    }


graph = StateGraph(AuraState)

# add node
graph.add_node("goal_analyzer", goal_node)
graph.add_node("planner",planner_node)
graph.add_node("rl",rl_node)
graph.add_node("execution", execution_node)
graph.add_node("reflection", reflection_node)

# connect node
graph.add_edge(START, "goal_analyzer")
graph.add_edge("goal_analyzer", "reflection")
graph.add_edge("reflection", "planner")
graph.add_edge("planner", "rl")
graph.add_edge("rl","execution")
graph.add_edge("execution", END)

# compile
aura = graph.compile()
