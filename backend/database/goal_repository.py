from backend.database.connection import SessionLocal
from backend.models.goal import Goal
from backend.models.user import User
from backend.models.task import Task


def create_goal(
    user_id: int,
    title: str,
    description: str | None = None,
    deadline: str | None = None,
    available_time: str | None = None,
    target: str | None = None,
    db=None
):
    close_db = db is None

    if close_db:
        db = SessionLocal()

    try:
        new_goal = Goal(
            user_id=user_id,
            title=title,
            description=description,
            deadline=deadline,
            available_time=available_time,
            target=target,
            status="active"
        )

        db.add(new_goal)
        db.flush()

        if close_db:
            db.commit()
            db.refresh(new_goal)

        return new_goal

    except Exception:
        if close_db:
            db.rollback()
        raise

    finally:
        if close_db:
            db.close()


def get_goals(user_id: int):
    db = SessionLocal()

    try:
        return (
            db.query(Goal)
            .filter(Goal.user_id == user_id)
            .order_by(Goal.created_at.desc())
            .all()
        )

    finally:
        db.close()


def get_goal(goal_id: int, user_id: int):
    db = SessionLocal()

    try:
        return (
            db.query(Goal)
            .filter(
                Goal.id == goal_id,
                Goal.user_id == user_id
            )
            .first()
        )

    finally:
        db.close()


def get_goal_tasks(goal_id: int, user_id: int):
    db = SessionLocal()

    try:
        goal = db.query(Goal).filter(
            Goal.id == goal_id,
            Goal.user_id == user_id
        ).first()

        if goal is None:
            return None

        return (
            db.query(Task)
            .filter(
                Task.goal_id == goal_id,
                Task.user_id == user_id
            )
            .order_by(Task.id.asc())
            .all()
        )

    finally:
        db.close()


def get_goal_progress(goal_id: int, user_id: int):
    tasks = get_goal_tasks(goal_id, user_id)

    if tasks is None:
        return None

    total_tasks = len(tasks)

    completed_tasks = sum(
        task.status == "completed"
        for task in tasks
    )

    pending_tasks = sum(
        task.status == "pending"
        for task in tasks
    )

    in_progress_tasks = sum(
        task.status == "in_progress"
        for task in tasks
    )

    cancelled_tasks = sum(
        task.status == "cancelled"
        for task in tasks
    )

    progress = (
        round(completed_tasks / total_tasks * 100, 2)
        if total_tasks > 0
        else 0.0
    )

    return {
        "goal_id": goal_id,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "in_progress_tasks": in_progress_tasks,
        "cancelled_tasks": cancelled_tasks,
        "progress": progress
    }


def update_goal(
    goal_id: int,
    user_id: int,
    updates: dict
):
    db = SessionLocal()

    try:
        goal = db.query(Goal).filter(
            Goal.id == goal_id,
            Goal.user_id == user_id
        ).first()

        if goal is None:
            return None

        allowed_fields = {
            "title",
            "description",
            "deadline",
            "available_time",
            "target",
            "status"
        }

        for field, value in updates.items():
            if field not in allowed_fields:
                raise ValueError(
                    f"Invalid goal field: {field}"
                )

            if field == "status" and value not in {
                "active", "completed", "cancelled"
            }:
                raise ValueError("Invalid goal status")

            if field == "title" and (
                not isinstance(value, str)
                or not value.strip()
            ):
                raise ValueError("Title cannot be empty")

            setattr(goal, field, value)

        db.commit()
        db.refresh(goal)

        return goal

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def delete_goal(goal_id: int, user_id: int):
    db = SessionLocal()

    try:
        goal = db.query(Goal).filter(
            Goal.id == goal_id,
            Goal.user_id == user_id
        ).first()

        if goal is None:
            return False

        # Preserve existing tasks and RL history.
        db.query(Task).filter(
            Task.goal_id == goal_id,
            Task.user_id == user_id
        ).update(
            {Task.goal_id: None},
            synchronize_session=False
        )

        db.delete(goal)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()