from backend.rl.user_stats import calculate_success_rate


if __name__ == "__main__":

    success_rate = calculate_success_rate(
        user_id=1
    )

    print("\n===== USER SUCCESS RATE =====")
    print("Success rate:", success_rate)
    print("Success percentage:", success_rate * 100, "%")