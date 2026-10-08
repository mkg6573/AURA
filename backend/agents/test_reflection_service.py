from backend.agents.reflection_service import generate_and_save_reflection


if __name__ == "__main__":

    reflection = generate_and_save_reflection(
        user_id=3
    )

    print("\n===== AUTOMATIC REFLECTION =====")

    if reflection is None:
        print("No outcomes available for reflection.")

    else:
        print("Reflection ID:", reflection.id)
        print("Summary:", reflection.summary)
        print("Strengths:", reflection.strengths)
        print("Weaknesses:", reflection.weaknesses)
        print("Recommendation:", reflection.recommendation)