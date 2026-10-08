from backend.agents.planner import create_plan


if __name__ == "__main__":

    plan = create_plan(
        goal="Master Data Structures and Algorithms",
        deadline="30 days",
        available_time="2 hours every day",
        target="Score above 90%",
        reflection=(
            "The user struggles with large tasks. "
            "Previous reflection recommends breaking large topics "
            "into smaller time-boxed sub-tasks."
        )
    )

    print("\n===== PLANNER WITH REFLECTION =====")

    for task in plan.tasks:
        print("\nTask:", task.title)
        print("Description:", task.description)
        print("Difficulty:", task.difficulty)