from backend.database.experience_repository import get_experiences
from backend.rl.rewards import calculate_action_rewards
from backend.rl.state import get_state_key

USER_ID = 3
EXPERIENCE_ID = 36

# Step 1: Retrieve the user's saved RL experiences.
experiences = get_experiences(USER_ID)

experience = next(
    (item for item in experiences if item.id == EXPERIENCE_ID),
    None
)

if experience is None:
    print("Experience 36 was not found for user 3.")
else:
    print("\n===== SAVED RL EXPERIENCE =====")
    print("Experience ID:", experience.id)
    print("Task ID:", experience.task_id)
    print("Action:", experience.action)
    print("Reward:", experience.reward)
    print("State:", experience.state)

    # Step 2: Calculate the state key.
    state_key = get_state_key(experience.state)
    print("\nState key:", state_key)

    # Step 3: Calculate learned rewards from stored experiences.
    action_rewards = calculate_action_rewards(USER_ID)

    print("\n===== LEARNED ACTION REWARDS =====")
    print(action_rewards)

    # Step 4: Check whether the recorded action has a learned reward.
    learned_reward = action_rewards.get(state_key, {}).get(
        experience.action
    )

    print("\n===== LEARNING VERIFICATION =====")

    if learned_reward is not None:
        print("SUCCESS: The action has a learned reward.")
        print("Action:", experience.action)
        print("Average reward:", learned_reward)
    else:
        print(
            "The action has no calculated reward for this state yet."
        )