from unittest.mock import MagicMock, patch

from backend.graph.workflow import reflection_node


def test_reflection_node_with_saved_reflection():

    # Simulate a saved reflection.
    reflection = MagicMock()
    reflection.summary = "The user completes short tasks consistently."
    reflection.strengths = "Consistent task completion."
    reflection.weaknesses = "Struggles with complex tasks."
    reflection.recommendation = "Break complex tasks into smaller steps."

    state = {
        "user_id": 3
    }

    with patch(
        "backend.graph.workflow.get_latest_reflection",
        return_value=reflection
    ) as mock_get_reflection:

        result = reflection_node(state)

        # Verify the correct user's reflection was requested.
        mock_get_reflection.assert_called_once_with(user_id=3)

        # Verify the reflection was formatted correctly.
        assert "The user completes short tasks consistently." in (
            result["reflection"]
        )

        assert "Consistent task completion." in result["reflection"]

        assert "Struggles with complex tasks." in result["reflection"]

        assert "Break complex tasks into smaller steps." in (
            result["reflection"]
        )

    print("Saved reflection retrieval test passed!")


def test_reflection_node_without_saved_reflection():

    state = {
        "user_id": 3
    }

    with patch(
        "backend.graph.workflow.get_latest_reflection",
        return_value=None
    ) as mock_get_reflection:

        result = reflection_node(state)

        mock_get_reflection.assert_called_once_with(user_id=3)

        assert result["reflection"] == ""

    print("Missing reflection test passed!")


if __name__ == "__main__":
    test_reflection_node_with_saved_reflection()
    test_reflection_node_without_saved_reflection()

    print("\nAll reflection-node tests passed!")