from unittest.mock import patch

from backend.database.experience_repository import create_experience
from backend.rl.decision import make_decision


def test_learning_improvement(test_db):

    user_id = 999

    # -----------------------------------------
    # 1. Define the same state for both actions
    # -----------------------------------------

    state = {
        "task_id": 1,
        "task_title": "Study Machine Learning",
        "priority": "medium",
        "status": "pending",
        "deadline": None,
        "available_time": "2 hours",
        "success_rate": 0.5,
        "difficulty": "medium"
    }

    # -----------------------------------------
    # 2. Store negative experience
    # -----------------------------------------

    create_experience(
        user_id=user_id,
        task_id=1,
        state=state,
        action="schedule_task",
        reward=-1.0,
        db=test_db
    )

    # -----------------------------------------
    # 3. Store positive experience
    # -----------------------------------------

    create_experience(
        user_id=user_id,
        task_id=2,
        state=state,
        action="split_task",
        reward=1.0,
        db=test_db
    )

    test_db.commit()

    # -----------------------------------------
    # 4. Verify learned average rewards
    # -----------------------------------------

    with patch(
        "backend.rl.decision.calculate_epsilon",
        return_value=0.0
    ):

        decision = make_decision(
            user_id=user_id,
            state=state
        )

    # -----------------------------------------
    # 5. Verify reward comparison
    # -----------------------------------------

    rewards = decision["action_rewards"]

    assert rewards["schedule_task"] == -1.0
    assert rewards["split_task"] == 1.0

    # -----------------------------------------
    # 6. Verify improved action selection
    # -----------------------------------------

    assert decision["action"] == "split_task"

    print("\n===== RL LEARNING IMPROVEMENT PASSED =====")
    print("Negative experience: PASSED")
    print("Positive experience: PASSED")
    print("Average reward calculation: PASSED")
    print("Best action selection: PASSED")

    print("\nLearned rewards:")

    print("schedule_task:", rewards["schedule_task"])
    print("split_task:", rewards["split_task"])

    print("\nSelected action:", decision["action"])