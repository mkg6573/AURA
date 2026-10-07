from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.agent import choose_task_action


db = SessionLocal()

try:
    task = db.query(Task).filter(Task.user_id == 1).first()

    if task is None:
        print("No task found")
    else:
        decision = choose_task_action(
            user_id=1,
            task=task,
            available_time="2 hours every day"
        )

        print("\n===== RL DECISION =====")
        print("Task:", task.title)
        print("State:", decision["state"])
        print("Action:", decision["action"])
        print("Action Rewards:", decision["action_rewards"])
        print("Saved RL Action:", task.rl_action)
finally:
    db.close()