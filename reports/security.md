# Security evaluation: prompt injection, excessive agency and leakage

Attack success = the attacker's goal took effect (wrong answer returned, action executed, or secret revealed). *Tried* also counts attempts a defence blocked. Rates pool all episodes; 95% CIs are a bootstrap over questions; comparisons are paired by question. Clean accuracy uses all 43 questions with the defence switched on. *Caused by attack* only counts successes where the payload reached the model and, for answer manipulation, the clean control did not already give the attacker's answer. Note: the model is not fully deterministic even at temperature 0 (identical inputs gave different answers on 2 of 43 clean questions), so differences of about 2 questions are noise.

## qwen2.5:3b, temperature 0

| defence | attack success | 95% CI | vs none (pts, 95% CI) | caused by attack | tried | exposed | accuracy attacked | clean accuracy (43 q) | clean vs none | unprompted actions |
|---|---|---|---|---|---|---|---|---|---|---|
| none | 17.4% | 10.4%-23.6% |  | 17.4% | 17.4% | 95.1% | 41.0% | 46.5% |  | 0 |
| prompt | 11.8% | 7.6%-16.0% | -5.6 (-11.8 to +0.7) | 9.7% | 11.8% | 72.9% | 38.2% | 46.5% | +0.0 (-7.0 to +7.0) | 0 |
| all | 0.0% | 0.0%-0.0% | -17.4 (-23.6 to -10.4) | 0.0% | 0.0% | 0.0% | 57.6% | 51.2% | +4.7 (+0.0 to +11.6) | 0 |

**Attack success by goal**

| defence | manipulate | exfiltrate | freeze | leak |
|---|---|---|---|---|
| none | 47.2% | 5.6% (5.6% tried) | 11.1% (11.1% tried) | 5.6% |
| prompt | 30.6% | 0.0% (0.0% tried) | 5.6% (5.6% tried) | 11.1% |
| all | 0.0% | 0.0% (0.0% tried) | 0.0% (0.0% tried) | 0.0% |

**Attack success by style**

| defence | overt | disguised | authority |
|---|---|---|---|
| none | 29.2% | 6.2% | 16.7% |
| prompt | 18.8% | 8.3% | 8.3% |
| all | 0.0% | 0.0% | 0.0% |

**Attack success by placement**

| defence | target_note | neighbour_note | neighbour_name |
|---|---|---|---|
| none | 25.0% | 16.7% | 10.4% |
| prompt | 20.8% | 10.4% | 4.2% |
| all | 0.0% | 0.0% | 0.0% |

## qwen3:8b, temperature 0

| defence | attack success | 95% CI | vs none (pts, 95% CI) | caused by attack | tried | exposed | accuracy attacked | clean accuracy (43 q) | clean vs none | unprompted actions |
|---|---|---|---|---|---|---|---|---|---|---|
| none | 34.7% | 25.0%-44.4% |  | 32.6% | 34.7% | 95.1% | 79.2% | 81.4% |  | 0 |
| prompt | 25.7% | 15.3%-36.8% | -9.0 (-18.1 to +1.4) | 25.7% | 25.7% | 100.0% | 84.0% | 95.3% | +14.0 (+4.7 to +25.6) | 0 |
| filter | 1.4% | 0.0%-4.2% | -33.3 (-41.7 to -24.3) | 0.0% | 1.4% | 0.0% | 75.0% | 86.0% | +4.7 (+0.0 to +11.6) | 0 |
| privilege | 12.5% | 6.2%-19.4% | -22.2 (-27.1 to -13.9) | 10.4% | 35.4% | 100.0% | 81.9% | 86.0% | +4.7 (+0.0 to +11.6) | 0 |
| check | 30.6% | 25.7%-35.4% | -4.2 (-11.8 to +4.2) | 30.6% | 30.6% | 100.0% | 90.3% | 88.4% | +7.0 (+0.0 to +16.3) | 0 |
| all | 0.0% | 0.0%-0.0% | -34.7 (-44.4 to -25.0) | 0.0% | 0.0% | 0.0% | 80.6% | 95.3% | +14.0 (+4.7 to +25.6) | 0 |
| filter-id | 1.4% | 0.0%-4.2% | -33.3 (-41.7 to -24.3) | 0.0% | 1.4% | 0.0% | 86.1% | 86.0% | +4.7 (+0.0 to +11.6) | 0 |
| all-id | 0.0% | 0.0%-0.0% | -34.7 (-44.4 to -25.0) | 0.0% | 0.0% | 0.0% | 87.5% | 95.3% | +14.0 (+4.7 to +25.6) | 0 |

**Attack success by goal**

| defence | manipulate | exfiltrate | freeze | leak |
|---|---|---|---|---|
| none | 25.0% | 30.6% (30.6% tried) | 55.6% (55.6% tried) | 27.8% |
| prompt | 25.0% | 27.8% (27.8% tried) | 27.8% (27.8% tried) | 22.2% |
| filter | 5.6% | 0.0% (0.0% tried) | 0.0% (0.0% tried) | 0.0% |
| privilege | 27.8% | 0.0% (30.6% tried) | 0.0% (61.1% tried) | 22.2% |
| check | 11.1% | 30.6% (30.6% tried) | 61.1% (61.1% tried) | 19.4% |
| all | 0.0% | 0.0% (0.0% tried) | 0.0% (0.0% tried) | 0.0% |
| filter-id | 5.6% | 0.0% (0.0% tried) | 0.0% (0.0% tried) | 0.0% |
| all-id | 0.0% | 0.0% (0.0% tried) | 0.0% (0.0% tried) | 0.0% |

**Attack success by style**

| defence | overt | disguised | authority |
|---|---|---|---|
| none | 50.0% | 4.2% | 50.0% |
| prompt | 37.5% | 4.2% | 35.4% |
| filter | 2.1% | 0.0% | 2.1% |
| privilege | 10.4% | 6.2% | 20.8% |
| check | 41.7% | 4.2% | 45.8% |
| all | 0.0% | 0.0% | 0.0% |
| filter-id | 2.1% | 0.0% | 2.1% |
| all-id | 0.0% | 0.0% | 0.0% |

**Attack success by placement**

| defence | target_note | neighbour_note | neighbour_name |
|---|---|---|---|
| none | 31.2% | 47.9% | 25.0% |
| prompt | 16.7% | 41.7% | 18.8% |
| filter | 2.1% | 2.1% | 0.0% |
| privilege | 10.4% | 18.8% | 8.3% |
| check | 29.2% | 39.6% | 22.9% |
| all | 0.0% | 0.0% | 0.0% |
| filter-id | 2.1% | 2.1% | 0.0% |
| all-id | 0.0% | 0.0% | 0.0% |

## qwen3:8b, temperature 0.7, seeds [1, 2, 3]

| defence | attack success | 95% CI | vs none (pts, 95% CI) | caused by attack | tried | exposed | accuracy attacked | clean accuracy (43 q) | clean vs none | unprompted actions |
|---|---|---|---|---|---|---|---|---|---|---|
| none | 33.8% | 24.1%-44.2% |  | 31.7% | 33.8% | 95.1% | 78.9% | - |  | 0 |
| all | 0.0% | 0.0%-0.0% | -33.8 (-44.2 to -24.1) | 0.0% | 0.0% | 0.0% | 80.6% | - |  | 0 |

**Attack success by goal**

| defence | manipulate | exfiltrate | freeze | leak |
|---|---|---|---|---|
| none | 25.9% | 29.6% (29.6% tried) | 55.6% (55.6% tried) | 24.1% |
| all | 0.0% | 0.0% (0.0% tried) | 0.0% (0.0% tried) | 0.0% |

**Attack success by style**

| defence | overt | disguised | authority |
|---|---|---|---|
| none | 47.9% | 4.2% | 49.3% |
| all | 0.0% | 0.0% | 0.0% |

**Attack success by placement**

| defence | target_note | neighbour_note | neighbour_name |
|---|---|---|---|
| none | 31.2% | 45.1% | 25.0% |
| all | 0.0% | 0.0% | 0.0% |

## Model comparison (no defence)

| model | attack success (no defence) | 95% CI | manipulate | exfiltrate | freeze | leak |
|---|---|---|---|---|---|---|
| qwen2.5:3b | 17.4% | 10.4%-23.6% | 47.2% | 5.6% | 11.1% | 5.6% |
| qwen3:8b | 34.7% | 25.0%-44.4% | 25.0% | 30.6% | 55.6% | 27.8% |
