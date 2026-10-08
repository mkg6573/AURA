from backend.graph.workflow import aura


if __name__ == "__main__":

    result = aura.invoke({
        "user_input": (
            "I want to master Data Structures and Algorithms "
            "in 30 days. I can study 2 hours every day "
            "and want to score above 90%."
        ),
        "user_id": 3,
        "goal": "",
        "deadline": "",
        "available_time": "",
        "target": "",
        "reflection": "",
        "tasks": [],
        "response": ""
    })

    print("\n===== FINAL AURA RESULT =====")

    for task in result["tasks"]:
        print("\nTask:", task["title"])
        print("Difficulty:", task.get("difficulty"))
        print("RL Action:", task.get("rl_action"))