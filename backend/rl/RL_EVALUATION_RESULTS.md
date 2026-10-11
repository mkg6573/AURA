# AURA RL Policy Evaluation

## 1. Objective

Evaluate AURA's reward-informed action-selection policy by
comparing it with a random baseline and an adaptive
epsilon-greedy policy.

## 2. Evaluation Setup

- Simulated states: 5
- Trials per state: 200
- Total trials per policy: 1,000
- Data source: Simulated reward estimates and outcomes
- Adaptive policy experience count: 25
- Adaptive exploration rate (epsilon): 0.1

## 3. Experiment 1: Learned Policy vs Random Baseline

| Metric | Random Baseline | Learned Policy |
|---|---:|---:|
| Average Reward | 0.310 | 0.680 |
| Best-Action Accuracy | 20.70% | 60.00% |

### Improvement

- Absolute average reward improvement: 0.370
- Relative average reward improvement: approximately 119.35%

The reward-informed policy outperformed the random baseline
in average reward and best-action accuracy in this simulation.

## 4. Experiment 2: Exploration vs Exploitation

| Policy | Average Reward |
|---|---:|
| Random Baseline | 0.311 |
| Greedy Learned Policy | 0.680 |
| Adaptive Epsilon-Greedy Policy | 0.644 |

### Interpretation

The greedy policy achieved the highest average reward in
this experiment.

The adaptive epsilon-greedy policy achieved an average
reward of 0.644 while maintaining an exploration rate of 0.1.

This policy explores alternative actions while primarily
exploiting the learned reward estimates.

Its average reward was 0.333 higher than the random baseline
and 0.036 lower than the greedy policy.

## 5. Conclusion

In the evaluated simulations, reward-informed action
selection outperformed random action selection.

The adaptive epsilon-greedy policy also outperformed the
random baseline while retaining an exploration mechanism.

These results provide preliminary evidence that reward-based
action selection can improve performance in the simulated
environment.

However, the reward tables and outcomes are simulated.
These experiments do not establish improved real-world task
completion rates or demonstrate generalization to real users.

Further evaluation using actual task outcomes is required.