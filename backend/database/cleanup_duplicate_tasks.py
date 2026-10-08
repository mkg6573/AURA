from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.models.experience import Experience


def has_history(db, task):
    outcomes = db.query(TaskOutcome).filter(
        TaskOutcome.task_id == task.id,
        TaskOutcome.user_id == task.user_id
    ).count()

    experiences = db.query(Experience).filter(
        Experience.task_id == task.id,
        Experience.user_id == task.user_id
    ).count()

    return outcomes > 0 or experiences > 0


def has_children(db, task):
    return db.query(Task).filter(
        Task.parent_task_id == task.id,
        Task.user_id == task.user_id
    ).count() > 0


def parent_exists(db, task):
    if task.parent_task_id is None:
        return False

    return db.query(Task).filter(
        Task.id == task.parent_task_id,
        Task.user_id == task.user_id
    ).first() is not None


def delete_duplicates(user_id: int):

    db = SessionLocal()

    try:
        tasks = (
            db.query(Task)
            .filter(Task.user_id == user_id)
            .order_by(Task.id.asc())
            .all()
        )

        seen_titles = {}
        delete_candidates = []

        for task in tasks:

            # Never delete RL/outcome history
            if has_history(db, task):
                seen_titles.setdefault(task.title, task)
                continue

            # Never delete active/completed tasks
            if task.status != "pending":
                seen_titles.setdefault(task.title, task)
                continue

            # Never delete a parent task
            if has_children(db, task):
                seen_titles.setdefault(task.title, task)
                continue

            # Never delete a child whose parent exists
            if parent_exists(db, task):
                seen_titles.setdefault(task.title, task)
                continue

            # Keep first task with this exact title
            if task.title not in seen_titles:
                seen_titles[task.title] = task
                continue

            delete_candidates.append(task)

        print("\n===== DELETING DUPLICATES =====")

        for task in delete_candidates:
            print(
                f"Deleting ID: {task.id} | "
                f"Title: {task.title}"
            )
            db.delete(task)

        db.commit()

        print(
            f"\nDeleted tasks: {len(delete_candidates)}"
        )

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    delete_duplicates(user_id=1)