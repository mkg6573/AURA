from backend.agents.reflection import reflect_on_outcomes


if __name__ == "__main__":

    outcomes = [
        {
            "task": "Study Python basics",
            "result": "completed",
            "feedback": "The task was easy to complete."
        },
        {
            "task": "Study Machine Learning",
            "result": "failed",
            "feedback": "The topic was too large for one session."
        },
        {
            "task": "Practice Python problems",
            "result": "completed",
            "feedback": "Practicing smaller problems worked well."
        }
    ]

    reflection = reflect_on_outcomes(outcomes)

    print("\n===== REFLECTION =====")
    print("Summary:", reflection.summary)

    print("\nStrengths:")
    for strength in reflection.strengths:
        print("-", strength)

    print("\nWeaknesses:")
    for weakness in reflection.weaknesses:
        print("-", weakness)

    print("\nRecommendation:")
    print(reflection.recommendation)