from backend.database.experience_repository import get_experiences
from backend.rl.rewards import calculate_action_rewards
from backend.rl.state import get_state_key
from backend.rl.policy import choose_action
from backend.rl.actions import ACTIONS


def test_real_policy_learning():
    user_id = 3

    # 1. Retrieve real experiences from Neon.
    experiences = get_experiences(user_id)

    assert experiences, (
        "No RL experiences found for this user."
    )

    print("Total saved experiences:", len(experiences))

    # 2. Calculate average rewards from saved experiences.
    learned_rewards = calculate_action_rewards(
        user_id=user_id
    )

    assert learned_rewards, (
        "No learned action rewards found."
    )

    # 3. Find a state that has multiple learned actions.
    selected_state = None
    state_rewards = None

    for state_key, rewards in learned_rewards.items():
        valid_rewards = {
            action: reward
            for action, reward in rewards.items()
            if action in ACTIONS
        }

        if len(valid_rewards) >= 2:
            selected_state = state_key
            state_rewards = valid_rewards
            break

    if state_rewards is None:
        print(
            "Not enough actions for one state to compare. "
            "Need at least two learned actions for the same state."
        )
        return

    print("\nState key:", selected_state)
    print("Learned rewards:", state_rewards)

    # 4. Disable exploration for deterministic testing.
    selected_action = choose_action(
        state={},
        action_rewards=state_rewards,
        epsilon=0.0
    )

    # 5. Verify that the highest-reward action was selected.
    expected_action = max(
        state_rewards,
        key=state_rewards.get
    )

    print("\nExpected action:", expected_action)
    print("Selected action:", selected_action)

    assert selected_action == expected_action, (
        "Policy did not select the highest-reward action."
    )

    print("\nReal policy learning test passed!")


if __name__ == "__main__":
    test_real_policy_learning()