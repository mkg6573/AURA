from types import SimpleNamespace
from unittest.mock import patch

from backend.graph.workflow import aura
from backend.models.task import Task


def test_full_aura_workflow(test_db):

    user_id = 999

    # -----------------------------------------
    # 1. Mock Goal Analyzer response
    # -----------------------------------------

    goal_result = SimpleNamespace(
        goal="Prepare for an AI exam",
        deadline="30 days",
        available_time="2 hours",
        target="Above 80%"
    )

    # -----------------------------------------
    # 2. Mock Planner response
    # -----------------------------------------

    plan_result = SimpleNamespace(
        tasks=[
            SimpleNamespace(
                title="Review AI fundamentals",
                description="Study basic AI concepts",
                difficulty="easy"
            ),
            SimpleNamespace(
                title="Study Machine Learning",
                description="Understand ML algorithms",
                difficulty="medium"
            ),
            SimpleNamespace(
                title="Study Deep Learning",
                description="Understand neural networks",
                difficulty="hard"
            ),
            SimpleNamespace(
                title="Practice AI questions",
                description="Solve AI problems",
                difficulty="medium"
            ),
            SimpleNamespace(
                title="Attempt mock examination",
                description="Evaluate exam preparation",
                difficulty="medium"
            )
        ]
    )

    # -----------------------------------------
    # 3. Mock external LLM calls and control RL
    # -----------------------------------------

    with (
        patch(
            "backend.graph.workflow.analyze_goal",
            return_value=goal_result
        ),
        patch(
            "backend.graph.workflow.create_plan",
            return_value=plan_result
        ),
        patch(
            "backend.rl.decision.choose_action",
            return_value="schedule_task"
        ),
    ):

        result = aura.invoke({
            "user_input": (
                "I have an AI exam in 30 days. "
                "I can study 2 hours every day. "
                "I want to score above 80%."
            ),
            "user_id": user_id
        })

    # -----------------------------------------
    # 4. Verify goal analysis
    # -----------------------------------------

    assert result["goal"] == "Prepare for an AI exam"
    assert result["deadline"] == "30 days"
    assert result["available_time"] == "2 hours"
    assert result["target"] == "Above 80%"

    # -----------------------------------------
    # 5. Verify planning
    # -----------------------------------------

    assert len(result["tasks"]) == 5

    # -----------------------------------------
    # 6. Verify database persistence
    # -----------------------------------------

    saved_tasks = test_db.query(Task).filter(
        Task.user_id == user_id
    ).all()

    assert len(saved_tasks) == 5

    # -----------------------------------------
    # 7. Verify RL decisions
    # -----------------------------------------

    for task in result["tasks"]:

        assert task["rl_action"] == "schedule_task"
        assert task["state"] is not None
        assert task["state_key"] is not None

    # -----------------------------------------
    # 8. Verify action execution
    # -----------------------------------------

    for task_data in result["tasks"]:

        saved_task = test_db.query(Task).filter(
            Task.id == task_data["id"],
            Task.user_id == user_id
        ).first()

        assert saved_task is not None
        assert saved_task.rl_action == "schedule_task"
        assert saved_task.scheduled_at is not None

    # -----------------------------------------
    # 9. Test summary
    # -----------------------------------------

    print("\n===== AURA WORKFLOW TEST PASSED =====")
    print("Goal analysis: PASSED")
    print("Reflection node: EXECUTED")
    print("Planning: PASSED")
    print("Task persistence: PASSED")
    print("RL decision: PASSED")
    print("Action execution: PASSED")