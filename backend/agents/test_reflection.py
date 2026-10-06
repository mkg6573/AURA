from backend.agents.reflection import reflect_on_outcomes


if __name__ == "__main__":

    outcomes = [
        {
            "task": "Study Machine Learning",
            "result": "completed",
            "reward": 1.0
        },
        {
            "task": "Practice ML questions",
            "result": "completed",
            "reward": 1.0
        },
        {
            "task": "Watch lecture",
            "result": "skipped",
            "reward": -0.5
        },
        {
            "task": "Take mock test",
            "result": "failed",
            "reward": -1.0
        }
    ]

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