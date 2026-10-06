from backend.database.experience_repository import (
    create_experience,
    get_experiences
)


if __name__ == "__main__":

    # Create a new experience
    experience = create_experience(
        user_id=1,
        task_id=1,
        state={
            "task_type": "study",
            "difficulty": "medium",
            "available_time": "2 hours"
        },
        action="schedule_at_6_pm",
        reward=1.0
    )

    print("\n===== NEW EXPERIENCE =====")
    print("ID:", experience.id)
    print("Action:", experience.action)
    print("Reward:", experience.reward)

    # Get all experiences of user 1
    experiences = get_experiences(user_id=1)

    print("\n===== ALL EXPERIENCES =====")

    for exp in experiences:
        print("\nID:", exp.id)
        print("Task ID:", exp.task_id)
        print("State:", exp.state)
        print("Action:", exp.action)
        print("Reward:", exp.reward)