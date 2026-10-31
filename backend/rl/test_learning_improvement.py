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