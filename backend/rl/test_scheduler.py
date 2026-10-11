from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from backend.rl.scheduler import choose_schedule_time


IST = ZoneInfo("Asia/Kolkata")


# Test 1: Schedule the first task
task1 = choose_schedule_time(
    duration_minutes=60,
    preferred_hour=18
)

print("Task 1:", task1)


# Test 2: Schedule the second task after Task 1 finishes
task1_end = task1 + timedelta(minutes=60)

task2 = choose_schedule_time(
    duration_minutes=60,
    preferred_hour=18,
    last_scheduled_at=task1_end
)

print("Task 2:", task2)


# Test 3: Schedule the third task after Task 2 finishes
task2_end = task2 + timedelta(minutes=60)

task3 = choose_schedule_time(
    duration_minutes=60,
    preferred_hour=18,
    last_scheduled_at=task2_end
)

print("Task 3:", task3)


# Assertions: Sequential scheduling
assert task1.tzinfo is not None
assert task2.tzinfo is not None
assert task3.tzinfo is not None

assert task2 > task1
assert task3 > task2

assert task1.hour >= 18
assert task2.hour >= 18
assert task3.hour >= 18

print("\nSequential scheduling tests passed!")


# Test 4: A task that cannot fit before 10 PM
# Use today's date so the test works on different days.

today = datetime.now(IST).date()

late_task = choose_schedule_time(
    duration_minutes=120,
    preferred_hour=18,
    last_scheduled_at=datetime(
        today.year,
        today.month,
        today.day,
        21,
        0,
        tzinfo=IST
    )
)

print("Late task:", late_task)

assert late_task.date() > today
assert late_task.hour == 18
assert late_task.minute == 0

print("Study-hour boundary test passed!")