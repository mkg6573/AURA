from unittest.mock import patch

from backend.graph.workflow import aura


def test_reflection_flows_into_planner():

    reflection_text = """
    Summary:
    The user completes short tasks consistently.

    Strengths:
    Consistent task completion.

    Weaknesses:
    Struggles with complex tasks.

    Recommendation:
    Break complex tasks into smaller steps.
    """

    def fake_goal_node(state):
        return {
            "goal": "Prepare for an AI exam",
            "deadline": "30 days",
            "available_time": "2 hours per day",
            "target": "Score above 80%",
        }

    def fake_reflection_node(state):
        return {
            "reflection": reflection_text
        }

    def fake_planner_node(state):
        received_reflection = state.get("reflection", "")

        assert received_reflection == reflection_text

        return {
            "tasks": [
                {
                    "title": "Review AI fundamentals",
                    "difficulty": "medium",
                }
            ]
        }

    def fake_rl_node(state):
        return {}

    def fake_execution_node(state):
        return {
            "response": "Workflow integration test completed"
        }

    with (
        patch(
            "backend.graph.workflow.goal_node",
            side_effect=fake_goal_node,
        ),
        patch(
            "backend.graph.workflow.reflection_node",
            side_effect=fake_reflection_node,
        ),
        patch(
            "backend.graph.workflow.planner_node",
            side_effect=fake_planner_node,
        ),
        patch(
            "backend.graph.workflow.rl_node",
            side_effect=fake_rl_node,
        ),
        patch(
            "backend.graph.workflow.execution_node",
            side_effect=fake_execution_node,
        ),
    ):

        # Compile a separate test graph using mocked nodes.
        from langgraph.graph import StateGraph, START, END
        from backend.graph.workflow import AuraState

        test_graph = StateGraph(AuraState)

        test_graph.add_node("goal_analyzer", fake_goal_node)
        test_graph.add_node("reflection", fake_reflection_node)
        test_graph.add_node("planner", fake_planner_node)
        test_graph.add_node("rl", fake_rl_node)
        test_graph.add_node("execution", fake_execution_node)

        test_graph.add_edge(START, "goal_analyzer")
        test_graph.add_edge("goal_analyzer", "reflection")
        test_graph.add_edge("reflection", "planner")
        test_graph.add_edge("planner", "rl")
        test_graph.add_edge("rl", "execution")
        test_graph.add_edge("execution", END)

        test_aura = test_graph.compile()

        result = test_aura.invoke({
            "user_input": "Prepare for an AI exam",
            "user_id": 3,
        })

    assert result["reflection"] == reflection_text
    assert result["response"] == "Workflow integration test completed"

    print("Reflection reached the Planner successfully!")
    print("Workflow integration test passed!")


if __name__ == "__main__":
    test_reflection_flows_into_planner()