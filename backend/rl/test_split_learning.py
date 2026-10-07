from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.action_executor import execute_action


db = SessionLocal()

try:
    task = Task(
        user_id=3,
        title="Prepare difficult Python topic",
        description="Study a difficult Python topic before the exam.",
        status="pending",
        priority="high",
        rl_action="split_task"
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    print("===== TEST TASK =====")
    print("Task ID:", task.id)
    print("RL Action:", task.rl_action)

finally:
    db.close()


result = execute_action(
    task=task,
    action="split_task",
    user_id=3
)

print("\n===== EXECUTION RESULT =====")
print(result)