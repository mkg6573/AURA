from backend.database.connection import SessionLocal
from backend.models.experience import Experience


def create_experience(
    user_id: int,
    task_id: int,
    state: dict,
    action: str,
    reward: float,
    outcome_id: int | None = None,
    db=None
):
    close_db = db is None

    if close_db:
        db = SessionLocal()

    try:
        # Prevent duplicate experiences for the same outcome.
        if outcome_id is not None:
            existing_experience = db.query(Experience).filter(
                Experience.outcome_id == outcome_id
            ).first()

            if existing_experience is not None:
                raise ValueError(
                    "An experience already exists for this outcome."
                )

        experience = Experience(
            user_id=user_id,
            task_id=task_id,
            outcome_id=outcome_id,
            state=state,
            action=action,
            reward=reward
        )

        db.add(experience)

        # Commit only when this function owns the session.
        if close_db:
            db.commit()
            db.refresh(experience)

        return experience

    except Exception:
        if close_db:
            db.rollback()
        raise

    finally:
        if close_db:
            db.close()


def get_experiences(user_id: int):
    db = SessionLocal()

    try:
        experiences = db.query(Experience).filter(
            Experience.user_id == user_id
        ).order_by(
            Experience.created_at.desc()
        ).all()

        return experiences

    finally:
        db.close()


def delete_experiences_by_task(
    user_id: int,
    task_id: int
):
    db = SessionLocal()

    try:
        deleted_count = db.query(Experience).filter(
            Experience.user_id == user_id,
            Experience.task_id == task_id
        ).delete(
            synchronize_session=False
        )

        db.commit()

        return deleted_count

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()