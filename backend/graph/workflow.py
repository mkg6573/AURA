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


# AURA State
class AuraState(TypedDict):
    user_input: str
    user_id: int
    goal: str
    deadline: str
    available_time: str
    target: str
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


# -------------------------
# Planner Node
# -------------------------
def planner_node(state:AuraState):

    plan = create_plan(
        goal=state["goal"],
        deadline=state["deadline"],
        available_time=state["available_time"],
        target=state["target"]
    )

    tasks = [
        {
            "title":task.title,
            "description":task.description,
            "difficulty": task.difficulty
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
                "difficulty": task.difficulty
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

    for task_data in state["tasks"]:

        # Get the real task from database
        db = SessionLocal()

        try:
            task = db.query(Task).filter(
                Task.id == task_data["id"],
                Task.user_id == state["user_id"]
            ).first()

        finally:
            db.close()

        if task is None:
            continue

        action = task_data["rl_action"]

        

        result = execute_action(
            task=task,
            action=action,
            user_id=state["user_id"]
        )

        executed_tasks.append({
            **task_data,
            "execution_result": result["message"]
        })

    return {
        "tasks": executed_tasks
    }


graph = StateGraph(AuraState)

# add node
graph.add_node("goal_analyzer", goal_node)
graph.add_node("planner",planner_node)
graph.add_node("rl",rl_node)
graph.add_node("execution", execution_node)

# connect node
graph.add_edge(START, "goal_analyzer")
graph.add_edge("goal_analyzer","planner")
graph.add_edge("planner", "rl")
graph.add_edge("rl","execution")
graph.add_edge("execution", END)

# compile
aura = graph.compile()


# -------------------------
# Test
# -------------------------

# if __name__ == "__main__":

#     result = aura.invoke({

#         "user_input":
#         "I have an AI exam in 30 days. "
#         "I can study 2 hours every day "
#         "and I want to score above 80%",

#         "user_id":1,

#         "goal": "",
#         "deadline": "",
#         "available_time": "",
#         "target": "",

#         "tasks": [],

#         "response": ""
#     })


#     print("\n===== AURA GOAL =====")

#     print("Goal:", result["goal"])
#     print("Deadline:", result["deadline"])
#     print("Available Time:", result["available_time"])
#     print("Target:", result["target"])


#     print("\n===== AURA TASKS =====")

#     for i, task in enumerate(result["tasks"], start=1):

#         print(f"\nTask {i}: {task['title']}")
#         print("Description:", task["description"])
#         print("RL Action:", task["rl_action"])
#         print("Execution:", task["execution_result"])