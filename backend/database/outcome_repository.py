from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome


def create_outcome(
    user_id: int,
    task_id: int,
    result: str,
    feedback: str | None = None,
    reward: float | None = None,
    completed_at=None
):
    db = SessionLocal()

    try:
        # Check that the task belongs to this user
        task = db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == user_id
        ).first()

        if task is None:
            return None

        outcome = TaskOutcome(
            user_id=user_id,
            task_id=task_id,
            result=result,
            feedback=feedback,
            reward=reward,
            completed_at=completed_at
        )

        db.add(outcome)
        db.commit()
        db.refresh(outcome)

        return outcome

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_outcomes(user_id:int):
    db = SessionLocal()

    try:
        outcomes = db.query(TaskOutcome).filter(
            TaskOutcome.user_id == user_id
        ).order_by(
            TaskOutcome.created_at.desc()
        ).all()
        return outcomes

    finally:
        db.close()


def get_reflection_outcomes(user_id: int, limit: int = 10):
    db = SessionLocal()

    try:
        outcomes = db.query(
            TaskOutcome,
            Task.title
        ).join(
            Task,
            Task.id == TaskOutcome.task_id
        ).filter(
            TaskOutcome.user_id == user_id
        ).order_by(
            TaskOutcome.created_at.desc()
        ).limit(limit).all()

        reflection_outcomes = []

        for outcome, task_title in outcomes:
            reflection_outcomes.append({
                "task": task_title,
                "result": outcome.result,
                "feedback": outcome.feedback
            })

        return reflection_outcomes

    finally:
        db.close()


def should_reflect(user_id: int, interval: int = 5) -> bool:
    db = SessionLocal()

    try:
        # Get the latest reflection
        from backend.models.reflection import ReflectionRecord

        latest_reflection = db.query(
            ReflectionRecord
        ).filter(
            ReflectionRecord.user_id == user_id
        ).order_by(
            ReflectionRecord.created_at.desc()
        ).first()

        # Get outcomes after the latest reflection
        query = db.query(TaskOutcome).filter(
            TaskOutcome.user_id == user_id
        )

        if latest_reflection is not None:
            query = query.filter(
                TaskOutcome.created_at > latest_reflection.created_at
            )

        new_outcome_count = query.count()

        return new_outcome_count >= interval

    finally:
        db.close()