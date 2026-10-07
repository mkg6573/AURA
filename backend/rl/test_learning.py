from backend.rl.learning import learn_from_outcome


if __name__ == "__main__":

    state = {
        "task_type": "study",
        "difficulty": "medium",
        "available_time": "2 hours",
        "deadline": "30 days",
        "success_rate": 0.8
    }

    experience = learn_from_outcome(
        user_id=1,
        task_id=1,
        state=state,
        action="schedule_task",
        result="completed"
    )

    print("\n===== LEARNING FROM OUTCOME =====")
    print("State:", experience.state)
    print("Action:", experience.action)
    print("Reward:", experience.reward)