from backend.rl.policy import choose_action


if __name__ == "__main__":

    action_rewards = {
        "schedule_task": 0.8,
        "split_task": 0.4,
        "increase_duration": -0.2,
        "decrease_duration": 0.1,
        "reschedule_task": 0.3
    }

    action = choose_action(
        action_rewards,
        epsilon=0.0
    )

    print("\n===== RL ACTION SELECTION =====")
    print("Known rewards:", action_rewards)
    print("Selected action:", action)