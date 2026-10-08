from backend.database.outcome_repository import get_reflection_outcomes
from backend.database.reflection_repository import create_reflection
from backend.agents.reflection import reflect_on_outcomes


if __name__ == "__main__":

    user_id = 3

    # 1. Get real outcomes
    outcomes = get_reflection_outcomes(user_id)

    print("\n===== OUTCOMES =====")
    print("Number of outcomes:", len(outcomes))

    # 2. Generate reflection using LLM
    reflection = reflect_on_outcomes(outcomes)

    print("\n===== GENERATED REFLECTION =====")
    print("Summary:", reflection.summary)
    print("Strengths:", reflection.strengths)
    print("Weaknesses:", reflection.weaknesses)
    print("Recommendation:", reflection.recommendation)

    # 3. Save reflection to database
    saved_reflection = create_reflection(
        user_id=user_id,
        summary=reflection.summary,
        strengths=reflection.strengths,
        weaknesses=reflection.weaknesses,
        recommendation=reflection.recommendation
    )

    print("\n===== SAVED REFLECTION =====")
    print("Reflection ID:", saved_reflection.id)
    print("User ID:", saved_reflection.user_id)
    print("Saved successfully!")