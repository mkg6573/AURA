from backend.database.outcome_repository import get_reflection_outcomes
from backend.agents.reflection import reflect_on_outcomes


if __name__ == "__main__":

    user_id = 3

    # Get real outcomes from PostgreSQL
    outcomes = get_reflection_outcomes(user_id)

    print("\n===== DATABASE OUTCOMES =====")
    print("Number of outcomes:", len(outcomes))

    for outcome in outcomes:
        print(outcome)

    # Send real outcomes to Reflection Agent
    reflection = reflect_on_outcomes(outcomes)

    print("\n===== AURA REFLECTION =====")

    print("\nSummary:")
    print(reflection.summary)

    print("\nStrengths:")
    for strength in reflection.strengths:
        print("-", strength)

    print("\nWeaknesses:")
    for weakness in reflection.weaknesses:
        print("-", weakness)

    print("\nRecommendation:")
    print(reflection.recommendation)