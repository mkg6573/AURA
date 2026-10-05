from backend.agents.planner import create_plan


if __name__ == "__main__":

    plan = create_plan(
        goal="Prepare for AI exam",
        deadline="30 days",
        available_time="2 hours every day",
        target="above 80%"
    )

    for i, task in enumerate(plan.tasks, start=1):
        print(f"\nTask {i}: {task.title}")
        print(f"Description: {task.description}")