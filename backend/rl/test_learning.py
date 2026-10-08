from backend.rl.learning import learn_from_outcome
from backend.rl.rewards import calculate_action_rewards


if __name__ == "__main__":

    user_id = 3

    # Same state AURA has already learned about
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

    # Simulate a negative result for split_task
    experience = learn_from_outcome(
        user_id=user_id,
        task_id=999,
        state=state,
        action="split_task",
        result="skipped"
    )

    print("\n===== NEW LEARNING EXPERIENCE =====")
    print("Experience ID:", experience.id)
    print("Action:", experience.action)
    print("Reward:", experience.reward)

    # Calculate rewards again after the new experience
    action_rewards = calculate_action_rewards(
        user_id=user_id
    )

    print("\n===== UPDATED ACTION REWARDS =====")

    for state_key, rewards in action_rewards.items():
        print(f"{state_key}: {rewards}")