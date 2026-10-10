from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from backend.rl.decision import make_decision
from backend.rl.action_executor import execute_action
from backend.rl.learning import learn_from_outcome


def test_full_learning_cycle():

    user_id = 3
    task_id = 501

    # ==========================================
    # 1. Define the task state
    # ==========================================
    state = {
        "difficulty": "medium",
        "priority": "medium",
        "available_time": "2 hours",
        "success_rate": 0.5
    }

    # Simulated experience storage.
    # No real database is used.
    experiences = [
        SimpleNamespace(
            state=state,
            action="schedule_task",
            reward=0.2
        ),
        SimpleNamespace(
            state=state,
            action="split_task",
            reward=0.8
        )
    ]

    # ==========================================
    # 2. Create a mock task
    # ==========================================
    task = MagicMock()
    task.id = task_id
    task.user_id = user_id
    task.title = "Prepare difficult Python topic"
    task.description = "Study advanced Python concepts"
    task.duration_minutes = 60

    subtask1 = SimpleNamespace(
        id=601,
        title="Prepare difficult Python topic - Part 1"
    )

    subtask2 = SimpleNamespace(
        id=602,
        title="Prepare difficult Python topic - Part 2"
    )

    # ==========================================
    # 3. Mock experience storage
    # ==========================================
    def save_mock_experience(**kwargs):
        experience = SimpleNamespace(
            state=kwargs["state"],
            action=kwargs["action"],
            reward=kwargs["reward"]
        )

        experiences.append(experience)
        return experience

    def get_mock_experiences(user_id):
        return experiences

    # ==========================================
    # 4. Run the learning cycle safely
    # ==========================================
    with (
        patch(
            "backend.rl.decision.get_experiences",
            side_effect=get_mock_experiences
        ),
        patch(
            "backend.rl.rewards.get_experiences",
            side_effect=get_mock_experiences
        ),
        patch(
            "backend.rl.decision.calculate_epsilon",
            return_value=0.0
        ),
        patch(
            "backend.rl.experience.create_experience",
            side_effect=save_mock_experience
        ),
        patch(
            "backend.rl.action_executor.create_subtask",
            side_effect=[subtask1, subtask2]
        )
    ):

        # --------------------------------------
        # A. Select the initial action
        # --------------------------------------
        first_decision = make_decision(
            user_id=user_id,
            state=state
        )

        first_action = first_decision["action"]

        print("\n===== BEFORE NEW EXPERIENCE =====")
        print("Learned rewards:", first_decision["action_rewards"])
        print("Selected action:", first_action)

        assert first_action == "split_task"

        # --------------------------------------
        # B. Execute the selected action
        # --------------------------------------
        execution_result = execute_action(
            task=task,
            action=first_action,
            user_id=user_id
        )

        print("\n===== ACTION EXECUTION =====")
        print("Execution result:", execution_result)

        assert execution_result["action"] == first_action
        assert len(execution_result["subtasks"]) == 2

        # --------------------------------------
        # C. Record a negative outcome
        # --------------------------------------
        # Simulate the user reporting that the action
        # did not produce a successful result.
        learned_experience = learn_from_outcome(
            user_id=user_id,
            task_id=task_id,
            state=state,
            action=first_action,
            reward=-1.0
        )

        print("\n===== NEW EXPERIENCE =====")
        print("Action:", learned_experience.action)
        print("Reward:", learned_experience.reward)

        assert learned_experience.action == "split_task"
        assert learned_experience.reward == -1.0

        # --------------------------------------
        # D. Simulate subsequent successful
        #    scheduling experiences
        # --------------------------------------
        for _ in range(4):
            learn_from_outcome(
                user_id=user_id,
                task_id=task_id,
                state=state,
                action="schedule_task",
                reward=1.0
            )

        # --------------------------------------
        # E. Make a new decision using the
        #    updated experience history
        # --------------------------------------
        second_decision = make_decision(
            user_id=user_id,
            state=state
        )

        print("\n===== AFTER LEARNING =====")
        print("Learned rewards:", second_decision["action_rewards"])
        print("Selected action:", second_decision["action"])

        # Scheduling should now have the higher average reward.
        assert (
            second_decision["action_rewards"]["schedule_task"]
            >
            second_decision["action_rewards"]["split_task"]
        )

        assert second_decision["action"] == "schedule_task"

        print("\nFull RL learning-cycle integration test passed!")


if __name__ == "__main__":
    test_full_learning_cycle()