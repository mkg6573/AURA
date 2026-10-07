from backend.rl.decision import make_decision


if __name__ == "__main__":

    state = {
        "task_type": "study",
        "difficulty": "medium",
        "available_time": "2 hours",
        "deadline": "30 days",
        "success_rate": 0.8
    }

    decision = make_decision(
        user_id=3,
        state=state,
        epsilon=0.0
    )

    print("\n===== AURA DECISION =====")
    print("State:", decision["state"])
    print("State Key:", decision["state_key"])
    print("Action rewards:", decision["action_rewards"])
    print("Selected action:", decision["action"])