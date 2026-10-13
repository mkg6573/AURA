from backend.rl.rewards import calculate_action_rewards
from backend.rl.decision import make_decision
from backend.rl.state import get_state_key
from backend.database.experience_repository import get_experiences
from backend.rl.policy import choose_action

# Use the test user's ID
USER_ID = 6

print("\n--- STEP 1: STORED EXPERIENCES ---")

experiences = get_experiences(USER_ID)

print("Experience count:", len(experiences))

for exp in experiences[:10]:
    print({
        "id": exp.id,
        "task_id": exp.task_id,
        "action": exp.action,
        "reward": exp.reward,
        "state": exp.state
    })

print("\n--- STEP 2: LEARNED REWARDS ---")

rewards = calculate_action_rewards(USER_ID)

for state_key, action_rewards in rewards.items():
    print(state_key, ":", action_rewards)

print("\n--- STEP 3: TEST A FUTURE DECISION ---")

state = {
    "task_id": 999,
    "task_title": "Test RL decision",
    "priority": "medium",
    "status": "pending",
    "deadline": None,
    "available_time": "3 hours daily",
    "success_rate": 0.0,
    "difficulty": "easy"
}

print("Test state key:", get_state_key(state))

decision = make_decision(
    user_id=USER_ID,
    state=state
)

print("Selected action:", decision["action"])
print("Action rewards:", decision["action_rewards"])
print("Epsilon:", decision["epsilon"])
print("Experience count:", decision["experience_count"])



print("\n--- STEP 4: CONTROLLED EXPLOITATION TEST ---")

test_rewards = {
    "schedule_task": 0.2,
    "increase_duration": 1.0,
    "split_task": -0.5
}

test_state = {
    "difficulty": "easy",
    "success_rate": 0.0,
    "available_time": "3 hours daily"
}

for i in range(10):
    action = choose_action(
        state=test_state,
        action_rewards=test_rewards,
        epsilon=0.0
    )

    print(f"Run {i + 1}: {action}")

    assert action == "increase_duration"

print("PASS: The policy consistently selects the highest-reward action.")