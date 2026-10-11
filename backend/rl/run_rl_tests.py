import subprocess
import sys
from pathlib import Path


TESTS = [
    (
        "Reward Calculation",
        "backend.rl.test_reward_calculation",
    ),
    (
        "Average Rewards and Invalid Actions",
        "backend.rl.test_rewards",
    ),
    (
        "Reward User Isolation",
        "backend.rl.test_reward_user_isolation",
    ),
    (
        "RL Learning Policy Integration",
        "backend.rl.test_learning_policy_integration",
    ),
    (
        "Adaptive Exploration",
        "backend.rl.test_adaptive_exploration",
    ),
    (
        "Exploration vs Exploitation",
        "backend.rl.test_exploration_vs_exploitation",
    ),
]


def main():
    project_root = Path(__file__).resolve().parents[2]

    passed = []
    failed = []

    print("=" * 60)
    print("AURA RL TEST RUNNER")
    print("=" * 60)

    for test_name, module_name in TESTS:
        print(f"\nRunning: {test_name}")
        print("-" * 60)

        result = subprocess.run(
            [sys.executable, "-m", module_name],
            cwd=project_root,
            capture_output=True,
            text=True,
        )

        if result.stdout:
            print(result.stdout, end="")

        if result.stderr:
            print(result.stderr, end="", file=sys.stderr)

        if result.returncode == 0:
            passed.append(test_name)
            print(f"RESULT: PASS - {test_name}")
        else:
            failed.append(test_name)
            print(f"RESULT: FAIL - {test_name}")

    print("\n" + "=" * 60)
    print("AURA RL TEST SUMMARY")
    print("=" * 60)
    print(f"Total tests: {len(TESTS)}")
    print(f"Passed:      {len(passed)}")
    print(f"Failed:      {len(failed)}")

    if passed:
        print("\nPassed tests:")
        for name in passed:
            print(f"  [PASS] {name}")

    if failed:
        print("\nFailed tests:")
        for name in failed:
            print(f"  [FAIL] {name}")

    print("=" * 60)

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())