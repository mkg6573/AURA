from backend.database.experience_repository import create_experience
from backend.rl.rewards import calculate_action_rewards
from backend.rl.decision import make_decision


if __name__ == "__main__":

    user_id = 3

    # Same state as a medium-medium task
    state = {
        "task_id": 5000,
        "task_title": "Learning loop test",
        "priority": "medium",
        "status": "pending",
        "deadline": "30 days",
        "available_time": "2 hours",
        "success_rate": 0.5625,
        "difficulty": "medium"
    }

    print("\n===== BEFORE LEARNING =====")

    before = make_decision(
        user_id=user_id,
        state=state,
        epsilon=0
    )

    print("State Key:", before["state_key"])
    print("Learned Rewards:", before["action_rewards"])
    print("Selected Action:", before["action"])

    # Simulate successful execution of split_task
    experience = create_experience(
        user_id=user_id,
        task_id=5000,
        state=state,
        action="split_task",
        reward=1.0
    )

    print("\n===== NEW EXPERIENCE =====")
    print("Experience ID:", experience.id)
    print("Action:", experience.action)
    print("Reward:", experience.reward)

    print("\n===== AFTER LEARNING =====")

    after = make_decision(
        user_id=user_id,
        state=state,
        epsilon=0
    )

    print("State Key:", after["state_key"])
    print("Learned Rewards:", after["action_rewards"])
    print("Selected Action:", after["action"])