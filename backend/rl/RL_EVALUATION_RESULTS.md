# AURA RL Policy Evaluation

## Objective
Compare a random action-selection baseline with AURA's
reward-informed policy.

## Evaluation Setup
- Simulated states: 5
- Trials per state: 200
- Total trials per policy: 1,000
- Exploration rate for learned policy: 0.0
- Data source: Simulated reward estimates and outcomes

## Results

| Metric | Random Baseline | Learned Policy |
|---|---:|---:|
| Average Reward | 0.310 | 0.680 |
| Best-Action Accuracy | 20.70% | 60.00% |

## Improvement
- Absolute average reward improvement: 0.370
- Relative average reward improvement: approximately 119.35%

## Conclusion
In this controlled simulation, the learned policy
outperformed the random baseline in average reward and
best-action accuracy.

These results demonstrate reward-informed action
selection under simulated conditions. They do not yet
establish improved real-world task completion rates.