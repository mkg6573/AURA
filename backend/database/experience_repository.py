from backend.database.connection import SessionLocal
from backend.models.experience import Experience


def create_experience(
    user_id: int,
    task_id: int,
    state: dict,
    action: str,
    reward: float
):
    db = SessionLocal()

    try:
        experience = Experience(
            user_id=user_id,
            task_id=task_id,
            state=state,
            action=action,
            reward=reward
        )

        db.add(experience)
        db.commit()
        db.refresh(experience)

        return experience

    except Exception:
        db.rollback()
        raise

    finally:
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