from backend.database.connection import SessionLocal
from backend.models.reflection import ReflectionRecord


def create_reflection(
    user_id: int,
    summary: str,
    strengths: list[str],
    weaknesses: list[str],
    recommendation: str
):
    db = SessionLocal()

    try:
        reflection = ReflectionRecord(
            user_id=user_id,
            summary=summary,
            strengths="\n".join(strengths),
            weaknesses="\n".join(weaknesses),
            recommendation=recommendation
        )

        db.add(reflection)
        db.commit()
        db.refresh(reflection)

        return reflection

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_reflections(user_id: int, limit: int = 10):
    db = SessionLocal()

    try:
        reflections = db.query(
            ReflectionRecord
        ).filter(
            ReflectionRecord.user_id == user_id
        ).order_by(
            ReflectionRecord.created_at.desc()
        ).limit(limit).all()

        return reflections

    finally:
        db.close()

def get_latest_reflection(user_id: int):
    db = SessionLocal()

    try:
        reflection = db.query(
            ReflectionRecord
        ).filter(
            ReflectionRecord.user_id == user_id
        ).order_by(
            ReflectionRecord.created_at.desc()
        ).first()

        return reflection

    finally:
        db.close()