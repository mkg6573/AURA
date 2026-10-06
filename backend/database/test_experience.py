from backend.database.experience_repository import create_experience


if __name__ == "__main__":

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

    print("\n===== RL EXPERIENCE =====")
    print("ID:", experience.id)
    print("User ID:", experience.user_id)
    print("Task ID:", experience.task_id)
    print("State:", experience.state)
    print("Action:", experience.action)
    print("Reward:", experience.reward)