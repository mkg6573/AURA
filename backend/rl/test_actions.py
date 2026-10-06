from backend.rl.actions import ACTIONS


if __name__ == "__main__":

    print("\n===== AURA ACTIONS =====")

    for action in ACTIONS:
        print("-", action)

    print("\nTotal actions:", len(ACTIONS))