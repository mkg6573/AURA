from types import SimpleNamespace
from backend.rl.state import build_task_state, state_to_features


if __name__ == "__main__":

    task = SimpleNamespace(
        id=1,
        title="Study Python",
        priority="medium",
        status="pending",
        deadline="30 days"
    )

    state = build_task_state(
        task=task,
        available_time="2 hours",
        success_rate=0.8,
        difficulty="medium"
    )

    print("\n===== RL STATE =====")

    for key, value in state.items():
        print(f"{key}: {value}")

    print("\n===== FEATURES =====")

    features = state_to_features(state)

    print(features)