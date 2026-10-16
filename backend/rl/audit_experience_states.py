from collections import defaultdict

from backend.database.connection import SessionLocal
from backend.models.experience import Experience
from backend.models.task_outcome import TaskOutcome
from backend.rl.actions import ACTIONS
from backend.rl.state import get_state_key


def audit_experience_states(user_id: int = 3):
    db = SessionLocal()

    try:
        outcomes = (
            db.query(TaskOutcome)
            .filter(TaskOutcome.user_id == user_id)
            .order_by(TaskOutcome.created_at.asc())
            .all()
        )

        if not outcomes:
            print(f"No outcomes found for user {user_id}.")
            return

        print("\n===== EXPERIENCE STATE AUDIT =====")
        print(f"User ID: {user_id}")
        print(f"Total outcomes: {len(outcomes)}")

        outcomes_with_experience = 0
        outcomes_without_experience = 0
        outcomes_with_valid_state = 0
        outcomes_with_invalid_action = 0

        for outcome in outcomes:
            experiences = (
                db.query(Experience)
                .filter(
                    Experience.user_id == user_id,
                    Experience.task_id == outcome.task_id,
                )
                .order_by(
                    Experience.created_at.asc(),
                    Experience.id.asc(),
                )
                .all()
            )

            print(
                f"\nOutcome ID: {outcome.id} | "
                f"Task ID: {outcome.task_id} | "
                f"Result: {outcome.result}"
            )

            if not experiences:
                outcomes_without_experience += 1
                print("  No matching experience found.")
                continue

            outcomes_with_experience += 1

            if len(experiences) > 1:
                print(
                    f"  WARNING: {len(experiences)} experiences "
                    "reference this task."
                )

            for experience in experiences:
                state = experience.state

                valid_state = isinstance(state, dict) and bool(state)
                valid_action = experience.action in ACTIONS

                if valid_state and valid_action:
                    outcomes_with_valid_state += 1

                    try:
                        state_key = get_state_key(state)
                    except (AttributeError, TypeError, ValueError):
                        state_key = "UNUSABLE_STATE"

                    print(
                        f"  Experience {experience.id}: "
                        f"action={experience.action}, "
                        f"reward={experience.reward}, "
                        f"state_key={state_key}"
                    )
                else:
                    if not valid_action:
                        outcomes_with_invalid_action += 1

                    print(
                        f"  Experience {experience.id}: "
                        f"action={experience.action}, "
                        f"valid_action={valid_action}, "
                        f"valid_state={valid_state}, "
                        f"state={state}"
                    )

        print("\n===== SUMMARY =====")
        print(
            "Outcomes with at least one experience:",
            outcomes_with_experience,
        )
        print(
            "Outcomes without experiences:",
            outcomes_without_experience,
        )
        print(
            "Valid state-action experience records:",
            outcomes_with_valid_state,
        )
        print(
            "Experiences with unsupported actions:",
            outcomes_with_invalid_action,
        )

        print(
            "\nNote: These counts describe experience records, "
            "not independent outcomes."
        )
        print("Read-only audit completed.")

    finally:
        db.close()


if __name__ == "__main__":
    user_id = int(input("Enter your AURA user ID: "))
    audit_experience_states(user_id)