from datetime import datetime
from zoneinfo import ZoneInfo

from backend.rl.scheduler import choose_schedule_time


IST = ZoneInfo("Asia/Kolkata")


# Test 1: First task
task1 = choose_schedule_time(
    duration_minutes=60,
    preferred_hour=18
)

print("Task 1:", task1)

# Test 2: Second task should start after Task 1
task2 = choose_schedule_time(
    duration_minutes=60,
    preferred_hour=18,
    last_scheduled_at=task1
)

print("Task 2:", task2)

# Test 3: Third task should respect the study-hour limit
task3 = choose_schedule_time(
    duration_minutes=60,
    preferred_hour=18,
    last_scheduled_at=task2
)

print("Task 3:", task3)


# Assertions
assert task1.tzinfo is not None
assert task2 > task1
assert task3 > task2

assert task1.hour >= 18
assert task2.hour >= 18
assert task3.hour >= 18

print("\nSequential scheduling tests passed!")

# Test 4: A task that cannot fit before 10 PM
late_task = choose_schedule_time(
    duration_minutes=120,
    preferred_hour=18,
    last_scheduled_at=datetime(
        2026, 10, 9, 21, 0, tzinfo=IST
    )
)

print("Late task:", late_task)

assert late_task.date().isoformat() == "2026-10-10"
assert late_task.hour == 18

print("Study-hour boundary test passed!")