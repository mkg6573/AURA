from backend.database.outcome_repository import get_reflection_outcomes
from backend.database.reflection_repository import create_reflection
from backend.agents.reflection import reflect_on_outcomes


def generate_and_save_reflection(user_id: int):

    # Get recent real outcomes
    outcomes = get_reflection_outcomes(
        user_id=user_id,
        limit=10
    )

    # No outcomes means there is nothing to reflect on
    if not outcomes:
        return None

    # Ask the Reflection Agent to analyze them
    reflection = reflect_on_outcomes(outcomes)

    # Save the generated reflection
    saved_reflection = create_reflection(
        user_id=user_id,
        summary=reflection.summary,
        strengths=reflection.strengths,
        weaknesses=reflection.weaknesses,
        recommendation=reflection.recommendation
    )

    return saved_reflection