from backend.database.connection import SessionLocal
from backend.models.task import Task
from datetime import datetime,timezone
from zoneinfo import ZoneInfo


def save_tasks(tasks: list,user_id:int):

    db = SessionLocal()

    try:
        saved_tasks = []

        for task in tasks:

            new_task = Task(
                title=task["title"],
                description=task["description"],
                status="pending",
                priority="medium",
                user_id=user_id
            )

            db.add(new_task)
            saved_tasks.append(new_task)

        db.commit()

        for task in saved_tasks:
            db.refresh(task)

        return saved_tasks

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_tasks(user_id:int):
    db = SessionLocal()
    try:
        tasks = db.query(Task).filter(Task.user_id==user_id)
        return tasks
    finally:
        db.close()


def update_task_status(task_id:int,status:str,user_id:int):
    db = SessionLocal()
    try:
        task= db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == user_id
        ).first()

        if task is None:
            return None

        task.status = status

        if status == "completed":
            task.completed_at = datetime.now(ZoneInfo("Asia/Kolkata")).replace(tzinfo=None)
        else:
            task.completed_at = None
        
        db.commit()
        db.refresh(task)

        return task

    except Exception:
        db.rollback()
        raise

    finally:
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
