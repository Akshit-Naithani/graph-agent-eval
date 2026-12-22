# Comparison

- **Before:** qwen2.5:3b / v1 / full (steps20) (`20261220-200104_finance_qwen2.5-3b_v1_full`)
- **After:** qwen2.5:3b / v2 / full (steps20) (`20261220-201305_finance_qwen2.5-3b_v2_full`)


| metric | before | after | change |
|---|---|---|---|
| accuracy | 16.3% | 39.5% | +23.3 pts |
| mean_f1 | 0.163 | 0.536 | +0.373 |
| strict_json_rate | 100.0% | 97.4% | -2.6 pts |
| answered_rate | 100.0% | 83.7% | -16.3 pts |
| mean_steps | 1.23 | 7.14 | +5.907 |
| step_limit_hits | 0 | 7 | +7 |
| invalid_tool_calls | 3 | 79 | +76 |
| entity_not_found | 0 | 10 | +10 |
| hallucinated_answer_items | 0 | 0 | +0 |
| repeated_calls | 0 | 73 | +73 |
| mean_latency_s | 3.65 | 20.87 | +17.212 |

| difficulty | before | after | change |
|---|---|---|---|
| easy | 0.0% | 64.3% | +64.3 pts |
| medium | 0.0% | 14.3% | +14.3 pts |
| hard | 46.7% | 40.0% | -6.7 pts |

## Regressions (1)

| id | difficulty | template | F1 | likely cause (after) |
|---|---|---|---|---|
| fin-043 | hard | sanctioned_borrowers | 1.00 -> 0.00 | step_limit |

## Improvements (20)

| id | difficulty | template | F1 |
|---|---|---|---|
| fin-001 | easy | direct_owners | 0.00 -> 1.00 |
| fin-002 | easy | direct_owners | 0.00 -> 0.80 |
| fin-004 | easy | direct_owners | 0.00 -> 0.80 |
| fin-005 | easy | lenders | 0.00 -> 1.00 |
| fin-006 | easy | lenders | 0.00 -> 1.00 |
| fin-007 | easy | lenders | 0.00 -> 1.00 |
| fin-008 | easy | lenders | 0.00 -> 1.00 |
| fin-009 | easy | country | 0.00 -> 1.00 |
| fin-010 | easy | country | 0.00 -> 1.00 |
| fin-011 | easy | country | 0.00 -> 1.00 |
| fin-012 | easy | fund_holdings | 0.00 -> 1.00 |
| fin-013 | easy | fund_holdings | 0.00 -> 0.86 |
| fin-014 | easy | fund_holdings | 0.00 -> 0.67 |
| fin-016 | medium | subsidiaries | 0.00 -> 0.46 |
| fin-017 | medium | subsidiaries | 0.00 -> 1.00 |
| fin-019 | medium | subsidiaries | 0.00 -> 0.67 |
| fin-021 | medium | effective_ownership | 0.00 -> 1.00 |
| fin-028 | medium | borrowers_in_country | 0.00 -> 0.44 |
| fin-029 | hard | exposure | 0.00 -> 0.67 |
| fin-031 | hard | exposure | 0.00 -> 0.67 |
