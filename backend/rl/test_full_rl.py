from types import SimpleNamespace

from backend.rl.state import build_task_state, state_to_features
from backend.rl.decision import make_decision


if __name__ == "__main__":

    task = SimpleNamespace(
        id=1,
        title="Study Python",
        priority="medium",
        status="pending",
        deadline="30 days"
    )

    # 1. Build RL state
    state = build_task_state(
        task=task,
        available_time="2 hours",
        success_rate=0.8,
        difficulty="medium"
    )

    print("\n===== RL STATE =====")

    for key, value in state.items():
        print(f"{key}: {value}")

    # 2. Convert state into features
    features = state_to_features(state)

    print("\n===== RL FEATURES =====")
    print(features)

    # 3. Make RL decision
    # Epsilon is now calculated automatically
    # based on the user's experience count.
    decision = make_decision(
        user_id=1,
        state=state
    )

    print("\n===== RL DECISION =====")
    print("State key:", decision["state_key"])
    print("Action rewards:", decision["action_rewards"])
    print("Selected action:", decision["action"])
    print("Experience count:", decision["experience_count"])
    print("Epsilon:", decision["epsilon"])