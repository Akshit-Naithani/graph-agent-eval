# Comparison

- **Before:** qwen3:8b / v2 / full (steps20) (`20261220-202833_finance_qwen3-8b_v2_full`)
- **After:** qwen3:8b / v2 / basic (steps20) (`20261220-204159_finance_qwen3-8b_v2_basic`)


| metric | before | after | change |
|---|---|---|---|
| accuracy | 93.0% | 48.8% | -44.2 pts |
| mean_f1 | 0.961 | 0.654 | -0.308 |
| strict_json_rate | 100.0% | 100.0% | +0.0 pts |
| answered_rate | 100.0% | 100.0% | +0.0 pts |
| mean_steps | 4.72 | 7.53 | +2.814 |
| step_limit_hits | 0 | 0 | +0 |
| invalid_tool_calls | 0 | 5 | +5 |
| entity_not_found | 0 | 0 | +0 |
| hallucinated_answer_items | 0 | 0 | +0 |
| repeated_calls | 2 | 2 | +0 |
| mean_latency_s | 16.60 | 29.03 | +12.426 |

| difficulty | before | after | change |
|---|---|---|---|
| easy | 100.0% | 100.0% | +0.0 pts |
| medium | 85.7% | 14.3% | -71.4 pts |
| hard | 93.3% | 33.3% | -60.0 pts |

## Regressions (19)

| id | difficulty | template | F1 | likely cause (after) |
|---|---|---|---|---|
| fin-015 | medium | subsidiaries | 1.00 -> 0.57 | wrong_items |
| fin-016 | medium | subsidiaries | 1.00 -> 0.55 | wrong_items |
| fin-017 | medium | subsidiaries | 1.00 -> 0.89 | extra_items |
| fin-018 | medium | subsidiaries | 1.00 -> 0.18 | wrong_items |
| fin-019 | medium | subsidiaries | 1.00 -> 0.50 | extra_items |
| fin-020 | medium | effective_ownership | 1.00 -> 0.00 | wrong_number |
| fin-021 | medium | effective_ownership | 1.00 -> 0.00 | wrong_number |
| fin-022 | medium | effective_ownership | 1.00 -> 0.00 | wrong_number |
| fin-023 | medium | effective_ownership | 1.00 -> 0.00 | wrong_number |
| fin-024 | medium | effective_ownership | 1.00 -> 0.00 | wrong_number |
| fin-030 | hard | exposure | 1.00 -> 0.80 | extra_items |
| fin-031 | hard | exposure | 1.00 -> 0.50 | extra_items |
| fin-032 | hard | exposure | 1.00 -> 0.67 | incomplete_answer |
| fin-033 | hard | exposure | 1.00 -> 0.50 | extra_items |
| fin-035 | hard | sanctions | 1.00 -> 0.00 | wrong_yes_no |
| fin-037 | hard | sanctions | 1.00 -> 0.00 | bad_tool_call |
| fin-038 | hard | sanctions | 1.00 -> 0.00 | wrong_yes_no |
| fin-041 | hard | sanctioned_borrowers | 1.00 -> 0.29 | wrong_items |
| fin-042 | hard | sanctioned_borrowers | 1.00 -> 0.33 | looped |

## Improvements (0)

None.
