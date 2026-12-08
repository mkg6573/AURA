from backend.database.experience_repository import get_experiences
from backend.rl.rewards import calculate_action_rewards
from backend.rl.policy import choose_action
from backend.rl.actions import ACTIONS
from backend.models.experience import Experience


def test_real_policy_learning(test_db):
    for task_id, (action, reward) in enumerate([("schedule_task", 1.0), ("split_task", -1.0)], start=1):
        test_db.add(Experience(user_id=3, task_id=task_id, state={"difficulty": "medium"},
                               action=action, reward=reward))
    test_db.commit()
    evaluate_user_policy(3)


def evaluate_user_policy(user_id):

    # 1. Retrieve persisted experiences.
    experiences = get_experiences(user_id)

    assert experiences, (
        "No RL experiences found for this user."
    )

    print("\n===== REAL RL POLICY EVALUATION =====")
    print("Total saved experiences:", len(experiences))

    # 2. Calculate average rewards.
    learned_rewards = calculate_action_rewards(
        user_id=user_id
    )

    assert learned_rewards, (
        "No learned action rewards found."
    )

    # 3. Find a state with multiple learned actions.
    comparable_states = []

    for state_key, rewards in learned_rewards.items():
        valid_rewards = {
            action: reward
            for action, reward in rewards.items()
            if action in ACTIONS
        }

        if len(valid_rewards) >= 2:
            comparable_states.append(
                (state_key, valid_rewards)
            )

    # Fail explicitly if the data is insufficient.
    assert comparable_states, (
        "Insufficient real experiences: no state has "
        "at least two actions with learned rewards. "
        "Collect more outcomes for comparable states."
    )

    # Evaluate the first state with multiple actions.
    selected_state, state_rewards = comparable_states[0]

    print("\nState key:", selected_state)
    print("Learned rewards:", state_rewards)

    # 4. Disable exploration.
    selected_action = choose_action(
        state={},
        action_rewards=state_rewards,
        epsilon=0.0,
    )

    # 5. Verify highest-average-reward selection.
    expected_action = max(
        state_rewards,
        key=state_rewards.get,
    )

    print("\nExpected action:", expected_action)
    print("Selected action:", selected_action)

    assert selected_action == expected_action, (
        "Policy did not select the action with the "
        "highest average learned reward."
    )

    print("\nReal policy learning test passed!")


if __name__ == "__main__":
    evaluate_user_policy(3)