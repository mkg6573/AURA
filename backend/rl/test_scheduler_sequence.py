from datetime import datetime
from zoneinfo import ZoneInfo

from backend.rl.scheduler import choose_schedule_time

IST = ZoneInfo("Asia/Kolkata")


def test_sequential_scheduling():
    previous_task_end = datetime(
        2027, 1, 15, 19, 0, tzinfo=IST
    )

    scheduled_at = choose_schedule_time(
        duration_minutes=60,
        preferred_hour=18,
        last_scheduled_at=previous_task_end
    )

    expected = datetime(
        2027, 1, 15, 19, 0, tzinfo=IST
    )

    assert scheduled_at == expected, (
        f"Expected {expected}, got {scheduled_at}"
    )

    print("Sequential scheduling test passed!")
    print("Previous task ends:", previous_task_end)
    print("Next task starts:", scheduled_at)


if __name__ == "__main__":
    test_sequential_scheduling()