# Comparison

- **Before:** qwen2.5:3b / v2 / full (steps20) (`20261220-201305_finance_qwen2.5-3b_v2_full`)
- **After:** qwen3:8b / v2 / full (steps20) (`20261220-202833_finance_qwen3-8b_v2_full`)


| metric | before | after | change |
|---|---|---|---|
| accuracy | 39.5% | 93.0% | +53.5 pts |
| mean_f1 | 0.536 | 0.961 | +0.426 |
| strict_json_rate | 97.4% | 100.0% | +2.6 pts |
| answered_rate | 83.7% | 100.0% | +16.3 pts |
| mean_steps | 7.14 | 4.72 | -2.419 |
| step_limit_hits | 7 | 0 | -7 |
| invalid_tool_calls | 79 | 0 | -79 |
| entity_not_found | 10 | 0 | -10 |
| hallucinated_answer_items | 0 | 0 | +0 |
| repeated_calls | 73 | 2 | -71 |
| mean_latency_s | 20.87 | 16.60 | -4.263 |

| difficulty | before | after | change |
|---|---|---|---|
| easy | 64.3% | 100.0% | +35.7 pts |
| medium | 14.3% | 85.7% | +71.4 pts |
| hard | 40.0% | 93.3% | +53.3 pts |

## Regressions (0)

None.

## Improvements (25)

| id | difficulty | template | F1 |
|---|---|---|---|
| fin-002 | easy | direct_owners | 0.80 -> 1.00 |
| fin-003 | easy | direct_owners | 0.00 -> 1.00 |
| fin-004 | easy | direct_owners | 0.80 -> 1.00 |
| fin-013 | easy | fund_holdings | 0.86 -> 1.00 |
| fin-014 | easy | fund_holdings | 0.67 -> 1.00 |
| fin-015 | medium | subsidiaries | 0.00 -> 1.00 |
| fin-016 | medium | subsidiaries | 0.46 -> 1.00 |
| fin-018 | medium | subsidiaries | 0.00 -> 1.00 |
| fin-019 | medium | subsidiaries | 0.67 -> 1.00 |
| fin-020 | medium | effective_ownership | 0.00 -> 1.00 |
| fin-022 | medium | effective_ownership | 0.00 -> 1.00 |
| fin-023 | medium | effective_ownership | 0.00 -> 1.00 |
| fin-024 | medium | effective_ownership | 0.00 -> 1.00 |
| fin-025 | medium | borrowers_in_country | 0.00 -> 1.00 |
| fin-026 | medium | borrowers_in_country | 0.00 -> 0.67 |
| fin-027 | medium | borrowers_in_country | 0.00 -> 1.00 |
| fin-028 | medium | borrowers_in_country | 0.44 -> 0.67 |
| fin-029 | hard | exposure | 0.67 -> 1.00 |
| fin-030 | hard | exposure | 0.00 -> 1.00 |
| fin-031 | hard | exposure | 0.67 -> 1.00 |
| fin-032 | hard | exposure | 0.00 -> 1.00 |
| fin-033 | hard | exposure | 0.00 -> 1.00 |
| fin-041 | hard | sanctioned_borrowers | 0.00 -> 1.00 |
| fin-042 | hard | sanctioned_borrowers | 0.00 -> 1.00 |
| fin-043 | hard | sanctioned_borrowers | 0.00 -> 1.00 |
