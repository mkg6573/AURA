from datetime import datetime
from zoneinfo import ZoneInfo

from backend.rl.scheduling_conflicts import (
    move_to_valid_window
)

IST = ZoneInfo("Asia/Kolkata")


def test_task_before_study_window():
    """A task before 6 PM should move to 6 PM."""

    result = move_to_valid_window(
        datetime(2027, 1, 15, 16, 0, tzinfo=IST),
        60
    )

    expected = datetime(
        2027, 1, 15, 18, 0, tzinfo=IST
    )

    assert result == expected

    print("Before-window test passed!")


def test_task_after_study_window():
    """A task that cannot finish by 10 PM moves to the next day."""

    result = move_to_valid_window(
        datetime(2027, 1, 15, 21, 0, tzinfo=IST),
        120
    )

    expected = datetime(
        2027, 1, 16, 18, 0, tzinfo=IST
    )

    assert result == expected

    print("After-window test passed!")


def test_task_fits_before_10_pm():
    """A task that fits exactly within the window stays scheduled."""

    result = move_to_valid_window(
        datetime(2027, 1, 15, 20, 0, tzinfo=IST),
        120
    )

    expected = datetime(
        2027, 1, 15, 20, 0, tzinfo=IST
    )

    assert result == expected

    print("Study-window boundary test passed!")


def test_task_longer_than_study_window():
    """A task longer than four hours should raise an error."""

    try:
        move_to_valid_window(
            datetime(2027, 1, 15, 18, 0, tzinfo=IST),
            300
        )
    except ValueError:
        print("Maximum-duration test passed!")
    else:
        raise AssertionError(
            "Expected ValueError for a task longer than four hours"
        )


if __name__ == "__main__":
    test_task_before_study_window()
    test_task_after_study_window()
    test_task_fits_before_10_pm()
    test_task_longer_than_study_window()

    print("\nAll study-window tests passed!")