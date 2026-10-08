from backend.rl.decision import make_decision


if __name__ == "__main__":

    state = {
        "task_id": 999,
        "task_title": "Test medium task",
        "priority": "medium",
        "status": "pending",
        "deadline": "30 days",
        "available_time": "2 hours",
        "success_rate": 0.5625,
        "difficulty": "medium"
    }

    decision = make_decision(
        user_id=3,
        state=state,
        epsilon=0
    )

    print("\n===== REAL LEARNED POLICY TEST =====")

    print("State Key:")
    print(decision["state_key"])

    print("\nLearned Rewards:")
    print(decision["action_rewards"])

    print("\nSelected Action:")
    print(decision["action"])