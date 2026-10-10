from unittest.mock import patch, MagicMock

from backend.agents.planner import create_plan


def test_reflection_influences_planning():

    goal = "Prepare for an AI exam"
    deadline = "30 days"
    available_time = "2 hours per day"
    target = "Score above 80%"

    reflection = """
    Strengths:
    The user consistently completes short tasks.

    Weaknesses:
    The user struggles with large, complex tasks.

    Recommendation:
    Break complex topics into smaller, manageable tasks.
    """

    # Mock the complete structured LLM object.
    with patch(
        "backend.agents.planner.structured_llm",
        new=MagicMock()
    ) as mock_llm:

        mock_llm.invoke.return_value = MagicMock()

        # Test planning without reflection.
        create_plan(
            goal=goal,
            deadline=deadline,
            available_time=available_time,
            target=target,
            reflection=""
        )

        prompt_without_reflection = (
            mock_llm.invoke.call_args.args[0]
        )

        assert "PREVIOUS REFLECTION" in prompt_without_reflection

        assert (
            "The user struggles with large, complex tasks"
            not in prompt_without_reflection
        )

        print("No-reflection prompt test passed!")

    # Test planning with reflection.
    with patch(
        "backend.agents.planner.structured_llm",
        new=MagicMock()
    ) as mock_llm:

        mock_llm.invoke.return_value = MagicMock()

        create_plan(
            goal=goal,
            deadline=deadline,
            available_time=available_time,
            target=target,
            reflection=reflection
        )

        prompt_with_reflection = (
            mock_llm.invoke.call_args.args[0]
        )

        assert (
            "The user struggles with large, complex tasks"
            in prompt_with_reflection
        )

        assert (
            "Break complex topics into smaller, manageable tasks"
            in prompt_with_reflection
        )

        print("Reflection prompt test passed!")

    print("\nReflection planning integration test passed!")


if __name__ == "__main__":
    test_reflection_influences_planning()