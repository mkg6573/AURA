from backend.database.outcome_repository import get_outcomes


def calculate_success_rate(user_id: int) -> float:
    """
    Calculate the user's task success rate
    from previous task outcomes.
    """

    outcomes = get_outcomes(user_id)

    if not outcomes:
        return 0.0

    successful_tasks = sum(
        1
        for outcome in outcomes
        if outcome.result == "completed"
    )

    return successful_tasks / len(outcomes)