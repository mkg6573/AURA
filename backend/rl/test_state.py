from backend.rl.state import build_state


if __name__ == "__main__":

    state = build_state(
        task_type="study",
        difficulty="medium",
        available_time="2 hours",
        deadline="30 days",
        success_rate=0.8
    )

    print("\n===== RL STATE =====")

    for key, value in state.items():
        print(f"{key}: {value}")