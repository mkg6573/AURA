from backend.rl.rewards import calculate_action_rewards


if __name__ == "__main__":

    action_rewards = calculate_action_rewards(
        user_id=1
    )

    print("\n===== ACTION REWARDS =====")

    for action, reward in action_rewards.items():
        print(f"{action}: {reward}")