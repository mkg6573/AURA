from backend.rl.agent import choose_task_action
from backend.rl.experience import record_experience


if __name__ == "__main__":

    # 1. AURA observes the current situation
    decision = choose_task_action(
        user_id=1,
        task_type="study",
        difficulty="medium",
        available_time="2 hours",
        deadline="30 days",
        success_rate=0.8
    )

    print("\n===== AURA RL DECISION =====")

    print("State:")
    print(decision["state"])

    print("\nPrevious Action Rewards:")
    print(decision["action_rewards"])

    print("\nSelected Action:")
    print(decision["action"])

    # 2. Simulate the result of the selected action
    reward = 1.0

    # 3. Store the complete RL experience
    experience = record_experience(
        user_id=1,
        task_id=1,
        state=decision["state"],
        action=decision["action"],
        reward=reward
    )

    print("\n===== EXPERIENCE STORED =====")
    print("Experience ID:", experience.id)
    print("Action:", experience.action)
    print("Reward:", experience.reward)