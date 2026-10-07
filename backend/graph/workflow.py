from typing import TypedDict
from langgraph.graph import StateGraph, START, END

from backend.agents.goal_analyzer import analyze_goal
from backend.agents.planner import create_plan
from backend.database.task_repository import save_tasks
from backend.rl.agent import choose_task_action
from backend.rl.user_stats import calculate_success_rate
from backend.rl.state import build_task_state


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
            "description":task.description
        }
        for task in plan.tasks
    ]

    # save tasks to database(neon)
    saved_tasks = save_tasks(tasks,user_id=state["user_id"])

    return {
        "tasks": [
            {
                "id":task.id,
                "title":task.title,
                "description":task.description
            }
            for task in saved_tasks
        ]
    }

graph = StateGraph(AuraState)

# add node
graph.add_node("goal_analyzer", goal_node)
graph.add_node("planner",planner_node)

# connect node
graph.add_edge(START, "goal_analyzer")
graph.add_edge("goal_analyzer","planner")
graph.add_edge("planner", END)

# compile
aura = graph.compile()


# -------------------------
# Test
# -------------------------

if __name__ == "__main__":

    result = aura.invoke({

        "user_input":
        "I have an AI exam in 30 days. "
        "I can study 2 hours every day "
        "and I want to score above 80%",

        "goal": "",
        "deadline": "",
        "available_time": "",
        "target": "",

        "tasks": [],

        "response": ""
    })


    print("\n===== AURA GOAL =====")

    print("Goal:", result["goal"])
    print("Deadline:", result["deadline"])
    print("Available Time:", result["available_time"])
    print("Target:", result["target"])


    print("\n===== AURA TASKS =====")

    for i, task in enumerate(result["tasks"], start=1):

        print(f"\nTask {i}: {task['title']}")
        print("Description:", task["description"])