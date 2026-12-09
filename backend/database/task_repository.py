from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.models.goal import Goal
from backend.models.user import User
from datetime import datetime
from zoneinfo import ZoneInfo


def save_tasks(
    tasks: list,
    user_id: int,
    goal_id: int | None = None,
    db=None
):
    close_db = db is None

    if close_db:
        db = SessionLocal()

    try:
        if goal_id is not None:
            goal = db.query(Goal).filter(
                Goal.id == goal_id,
                Goal.user_id == user_id
            ).first()

            if goal is None:
                raise ValueError(
                    "Goal not found or access denied"
                )

        saved_tasks = []

        for task in tasks:
            new_task = Task(
                title=task["title"],
                description=task.get("description"),
                status="pending",
                priority=task.get("priority", "medium"),
                difficulty=task.get("difficulty", "medium"),
                available_time=task.get("available_time"),
                duration_minutes=task.get("duration_minutes"),
                deadline=task.get("deadline"),
                user_id=user_id,
                goal_id=goal_id
            )

            db.add(new_task)
            saved_tasks.append(new_task)

        db.flush()

        if close_db:
            db.commit()

            for task in saved_tasks:
                db.refresh(task)

        return saved_tasks

    except Exception:
        if close_db:
            db.rollback()
        raise

    finally:
        if close_db:
            db.close()


def get_tasks(user_id: int):
    db = SessionLocal()

    try:
        return (
            db.query(Task)
            .filter(Task.user_id == user_id)
            .all()
        )

    finally:
        db.close()


def update_task_status(
    task_id: int,
    status: str,
    user_id: int,
    db=None
):
    close_db = db is None

    if close_db:
        db = SessionLocal()

    try:
        task = db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == user_id
        ).first()

        if task is None:
            return None

        task.status = status

        if status == "completed":
            task.completed_at = datetime.now(
                ZoneInfo("Asia/Kolkata")
            )
        else:
            task.completed_at = None

        if close_db:
            db.commit()
            db.refresh(task)

        return task

    except Exception:
        if close_db:
            db.rollback()
        raise

    finally:
        if close_db:
            db.close()


def delete_task(
    task_id: int,
    user_id: int
):
    db = SessionLocal()

    try:
        task = db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == user_id
        ).first()

        if task is None:
            return False

        db.delete(task)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def create_subtask(
    user_id: int,
    parent_task_id: int,
    title: str,
    description: str,
    db=None
):
    close_db = db is None

    if close_db:
        db = SessionLocal()

    try:
        parent_task = db.query(Task).filter(
            Task.id == parent_task_id,
            Task.user_id == user_id
        ).first()

        if parent_task is None:
            return None

        subtask = Task(
            user_id=user_id,
            parent_task_id=parent_task_id,
            goal_id=parent_task.goal_id,
            title=title,
            description=description,
            status="pending",
            priority=parent_task.priority,
            deadline=parent_task.deadline,
            difficulty=parent_task.difficulty,
            available_time=parent_task.available_time,
            scheduled_at=None        
        )

        db.add(subtask)
        db.flush()

        if close_db:
            db.commit()
            db.refresh(subtask)

        return subtask

    except Exception:
        if close_db:
            db.rollback()
        raise

    finally:
        if close_db:
            db.close()


def delete_test_tasks(user_id: int):
    db = SessionLocal()

    try:
        test_keywords = [
            "Test AURA API",
            "Test subtask",
            "Test easy task",
            "Test hard task"
        ]

        tasks = db.query(Task).filter(
            Task.user_id == user_id,
            Task.title.in_(test_keywords)
        ).all()

        deleted_count = len(tasks)

        for task in tasks:
            db.delete(task)

        db.commit()

        return deleted_count

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def schedule_task(
    task_id: int,
    user_id: int,
    scheduled_at: datetime,
    db=None
):
    close_db = db is None

    if close_db:
        db = SessionLocal()

    try:
        task = db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == user_id
        ).first()

        if task is None:
            return None

        task.scheduled_at = scheduled_at

        if close_db:
            db.commit()
            db.refresh(task)
        else:
            db.flush()

        return task

    except Exception:
        if close_db:
            db.rollback()
        raise

    finally:
        if close_db:
            db.close()


def update_task_duration(
    task_id: int,
    user_id: int,
    duration_minutes: int,
    db=None
):
    close_db = db is None

    if close_db:
        db = SessionLocal()

    try:
        task = db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == user_id
        ).first()

        if task is None:
            return None

        task.duration_minutes = duration_minutes

        if close_db:
            db.commit()
            db.refresh(task)
        else:
            db.flush()

        return task

    except Exception:
        if close_db:
            db.rollback()
        raise

    finally:
        if close_db:
            db.close()