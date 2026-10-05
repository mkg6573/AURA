from backend.database.user_repository import create_user


if __name__ == "__main__":

    user = create_user(
        name="AURA User",
        email="aura@example.com"
    )

    print("\n===== USER CREATED =====")
    print("ID:", user.id)
    print("Name:", user.name)
    print("Email:", user.email)