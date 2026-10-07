from backend.rl.policy import choose_action


if __name__ == "__main__":

    state = {
        "task_type": "study",
        "difficulty": "medium",
        "available_time": "2 hours",
        "deadline": "30 days",
        "success_rate": 0.8
    }

    action_rewards = {
        "schedule_task": 0.8,
        "split_task": 0.4,
        "increase_duration": -0.2,
        "decrease_duration": 0.1,
        "reschedule_task": 0.3
    }
 
    action = choose_action(
        state=state,
        action_rewards=action_rewards,
        epsilon=0.0
    )

    print("\n===== RL DECISION =====")
    print("State:", state)
    print("Known rewards:", action_rewards)
    print("Selected action:", action)