from unittest.mock import patch

from backend.rl.decision import make_decision


def test_aura_adapts_when_action_rewards_change():
    user_id = 999

    # Keep the state identical across all experiences.
    state = {
        "task_id": 100,
        "task_title": "Prepare for AI exam",
        "priority": "medium",
        "status": "pending",
        "deadline": None,
        "available_time": "2 hours",
        "success_rate": 0.5,
        "difficulty": "medium",
    }

    experiences = []

    def add_experience(task_id, action, reward):
        experiences.append(
            type(
                "Experience",
                (),
                {
                    "user_id": user_id,
                    "task_id": task_id,
                    "state": state,
                    "action": action,
                    "reward": reward,
                },
            )()
        )

    # Phase 1: split_task performs better.
    initial_experiences = [
        ("schedule_task", -0.5),
        ("schedule_task", -0.4),
        ("schedule_task", -0.6),
        ("split_task", 0.8),
        ("split_task", 0.9),
        ("split_task", 0.7),
    ]

    for task_id, (action, reward) in enumerate(
        initial_experiences, start=1
    ):
        add_experience(task_id, action, reward)

    # Prevent random exploration so the highest-reward
    # action is selected deterministically.
    with (
        patch(
            "backend.rl.decision.get_experiences",
            side_effect=lambda uid: list(experiences),
        ),
        patch(
            "backend.rl.rewards.get_experiences",
            side_effect=lambda uid: list(experiences),
        ),
        patch(
            "backend.rl.decision.calculate_epsilon",
            return_value=0.0,
        ),
    ):
        first_decision = make_decision(user_id, state)

        print("\n===== PHASE 1 =====")
        print("Rewards:", first_decision["action_rewards"])
        print("Selected action:", first_decision["action"])

        assert first_decision["action"] == "split_task"

        # Phase 2: new outcomes favor schedule_task.
        new_experiences = [
            ("schedule_task", 1.0),
            ("schedule_task", 1.0),
            ("schedule_task", 1.0),
            ("schedule_task", 1.0),
            ("split_task", -1.0),
            ("split_task", -1.0),
            ("split_task", -1.0),
            ("split_task", -1.0),
        ]

        start_id = len(experiences) + 1

        for task_id, (action, reward) in enumerate(
            new_experiences, start=start_id
        ):
            add_experience(task_id, action, reward)

        second_decision = make_decision(user_id, state)

        print("\n===== PHASE 2 =====")
        print("Rewards:", second_decision["action_rewards"])
        print("Selected action:", second_decision["action"])

        assert (
            second_decision["action_rewards"]["schedule_task"]
            > second_decision["action_rewards"]["split_task"]
        )

        assert second_decision["action"] == "schedule_task"

    print("\nAURA policy adaptation test passed!")


if __name__ == "__main__":
    test_aura_adapts_when_action_rewards_change()