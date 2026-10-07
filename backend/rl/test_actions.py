from backend.rl.actions import is_valid_action


if __name__ == "__main__":

    print("schedule_task:",
          is_valid_action("schedule_task"))

    print("split_task:",
          is_valid_action("split_task"))

    print("schedule_at_6_pm:",
          is_valid_action("schedule_at_6_pm"))