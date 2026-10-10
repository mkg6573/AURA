from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from backend.main import record_task_outcome, OutcomeRequest


def test_shared_transaction():
    user_id = 3
    task_id = 5000

    # Simulate a task with an assigned RL action.
    task = SimpleNamespace(
        id=task_id,
        user_id=user_id,
        title="Transaction test",
        priority="medium",
        status="pending",
        deadline=None,
        available_time="2 hours",
        difficulty="medium",
        rl_action="split_task",
        completed_at=None
    )

    # Simulate the saved outcome and experience.
    outcome = SimpleNamespace(
        id=100,
        task_id=task_id,
        result="completed",
        feedback="Test",
        reward=1.0,
        completed_at=None
    )

    experience = SimpleNamespace(id=200)

    # Mock the database session.
    mock_db = MagicMock()

    # First query finds the task; second finds no existing outcome.
    mock_db.query.return_value.filter.return_value.first.side_effect = [
        task,
        None
    ]

    with (
        patch(
            "backend.main.SessionLocal",
            return_value=mock_db
        ),
        patch(
            "backend.main.calculate_success_rate",
            return_value=0.8
        ),
        patch(
            "backend.main.calculate_reward",
            return_value=1.0
        ),
        patch(
            "backend.main.create_outcome",
            return_value=outcome
        ) as mock_create_outcome,
        patch(
            "backend.main.update_task_status",
            return_value=task
        ) as mock_update_status,
        patch(
            "backend.main.learn_from_outcome",
            return_value=experience
        ) as mock_learn,
        patch(
            "backend.main.should_reflect",
            return_value=False
        )
    ):
        request = OutcomeRequest(
            result="completed",
            feedback="Test"
        )

        response = record_task_outcome(
            task_id=task_id,
            request=request,
            current_user_id=user_id
        )

        # All three operations must receive the same session.
        assert mock_create_outcome.call_args.kwargs["db"] is mock_db
        assert mock_update_status.call_args.kwargs["db"] is mock_db
        assert mock_learn.call_args.kwargs["db"] is mock_db

        # The transaction must commit once.
        mock_db.commit.assert_called_once()

        # The response should contain the saved experience ID.
        assert response["experience_id"] == experience.id

        print("Shared transaction test passed!")
        print("Outcome, task update, and experience use the same session.")
        print("Database commit verified.")

def test_shared_transaction_rollback():
    user_id = 3
    task_id = 5001

    task = SimpleNamespace(
        id=task_id,
        user_id=user_id,
        title="Rollback test",
        priority="medium",
        status="pending",
        deadline=None,
        available_time="2 hours",
        difficulty="medium",
        rl_action="split_task",
        completed_at=None
    )

    mock_db = MagicMock()

    # First query finds the task; second finds no existing outcome.
    mock_db.query.return_value.filter.return_value.first.side_effect = [
        task,
        None
    ]

    with (
        patch(
            "backend.main.SessionLocal",
            return_value=mock_db
        ),
        patch(
            "backend.main.calculate_success_rate",
            return_value=0.8
        ),
        patch(
            "backend.main.calculate_reward",
            return_value=1.0
        ),
        patch(
            "backend.main.create_outcome",
            return_value=SimpleNamespace(
                id=101,
                task_id=task_id,
                result="completed",
                feedback="Rollback test",
                reward=1.0,
                completed_at=None
            )
        ),
        patch(
            "backend.main.update_task_status",
            return_value=task
        ),
        patch(
            "backend.main.learn_from_outcome",
            side_effect=RuntimeError(
                "Simulated experience-saving failure"
            )
        ),
        patch(
            "backend.main.should_reflect",
            return_value=False
        )
    ):
        try:
            record_task_outcome(
                task_id=task_id,
                request=OutcomeRequest(
                    result="completed",
                    feedback="Rollback test"
                ),
                current_user_id=user_id
            )
        except RuntimeError as error:
            assert str(error) == "Simulated experience-saving failure"
        else:
            raise AssertionError("Expected experience-saving failure")

        mock_db.rollback.assert_called_once()
        mock_db.commit.assert_not_called()

        print("Transaction rollback test passed!")
        print("Rollback called once.")
        print("No commit occurred after the failure.")



if __name__ == "__main__":
    test_shared_transaction()
    test_shared_transaction_rollback()