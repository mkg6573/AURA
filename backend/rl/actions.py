ACTIONS = [
    "schedule_task",
    "split_task",
    "increase_duration",
    "decrease_duration",
    "reschedule_task"
]


def is_valid_action(action: str) -> bool:
    
    return action in ACTIONS