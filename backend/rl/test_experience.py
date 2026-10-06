from backend.rl.experience import record_experience


if __name__ == "__main__":

    experience = record_experience(
        user_id=1,
        task_id=1,
        state={
            "task_type": "study",
            "difficulty": "medium",
            "available_time": "2 hours",
            "deadline": "30 days",
            "success_rate": 0.8
        },
        action="schedule_task",
        reward=1.0
    )

    print("\n===== RL EXPERIENCE =====")
    print("Experience ID:", experience.id)
    print("Task ID:", experience.task_id)
    print("State:", experience.state)
    print("Action:", experience.action)
    print("Reward:", experience.reward)