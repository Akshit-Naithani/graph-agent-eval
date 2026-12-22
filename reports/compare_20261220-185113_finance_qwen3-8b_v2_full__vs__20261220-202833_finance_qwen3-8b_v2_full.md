# Comparison

- **Before:** qwen3:8b / v2 / full (`20261220-185113_finance_qwen3-8b_v2_full`)
- **After:** qwen3:8b / v2 / full (steps20) (`20261220-202833_finance_qwen3-8b_v2_full`)


| metric | before | after | change |
|---|---|---|---|
| accuracy | 83.7% | 93.0% | +9.3 pts |
| mean_f1 | 0.884 | 0.961 | +0.078 |
| strict_json_rate | 100.0% | 100.0% | +0.0 pts |
| answered_rate | 93.0% | 100.0% | +7.0 pts |
| mean_steps | 4.56 | 4.72 | +0.163 |
| step_limit_hits | 3 | 0 | -3 |
| invalid_tool_calls | 0 | 0 | +0 |
| entity_not_found | 0 | 0 | +0 |
| hallucinated_answer_items | 0 | 0 | +0 |
| repeated_calls | 2 | 2 | +0 |
| mean_latency_s | 17.74 | 16.60 | -1.136 |

| difficulty | before | after | change |
|---|---|---|---|
| easy | 100.0% | 100.0% | +0.0 pts |
| medium | 78.6% | 85.7% | +7.1 pts |
| hard | 73.3% | 93.3% | +20.0 pts |

## Regressions (0)

None.

## Improvements (4)

| id | difficulty | template | F1 |
|---|---|---|---|
| fin-025 | medium | borrowers_in_country | 0.00 -> 1.00 |
| fin-032 | hard | exposure | 0.67 -> 1.00 |
| fin-041 | hard | sanctioned_borrowers | 0.00 -> 1.00 |
| fin-042 | hard | sanctioned_borrowers | 0.00 -> 1.00 |
