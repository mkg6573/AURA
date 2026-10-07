from backend.rl.agent import choose_task_action


if __name__ == "__main__":

    decision = choose_task_action(
        user_id=1,
        task_type="study",
        difficulty="medium",
        available_time="2 hours",
        deadline="30 days",
        success_rate=0.8
    )

    print("\n===== AURA RL AGENT =====")
    print("State:", decision["state"])
    print("Action rewards:", decision["action_rewards"])
    print("Selected action:", decision["action"])