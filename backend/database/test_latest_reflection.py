from backend.database.reflection_repository import get_latest_reflection


if __name__ == "__main__":

    user_id = 3

    reflection = get_latest_reflection(user_id)

    print("\n===== LATEST REFLECTION =====")

    if reflection is None:
        print("No reflection found.")
    else:
        print("ID:", reflection.id)
        print("Summary:", reflection.summary)
        print("Strengths:", reflection.strengths)
        print("Weaknesses:", reflection.weaknesses)
        print("Recommendation:", reflection.recommendation)