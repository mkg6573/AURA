from backend.database.reflection_repository import create_reflection


if __name__ == "__main__":

    reflection = create_reflection(
        user_id=3,
        summary="Test reflection from AURA.",
        strengths=[
            "Completed tasks consistently",
            "Good performance on practice tasks"
        ],
        weaknesses=[
            "Skipped one difficult task"
        ],
        recommendation="Break difficult tasks into smaller parts."
    )

    print("\n===== SAVED REFLECTION =====")
    print("ID:", reflection.id)
    print("User ID:", reflection.user_id)
    print("Summary:", reflection.summary)
    print("Strengths:", reflection.strengths)
    print("Weaknesses:", reflection.weaknesses)
    print("Recommendation:", reflection.recommendation)
    print("Created At:", reflection.created_at)