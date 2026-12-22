# Aggregate results

Accuracy averages each question over the seeds. The 95% CI comes from a bootstrap over questions. The seed range is the lowest and highest single-run accuracy.

| configuration | runs | accuracy | 95% CI (questions) | seed range | easy | medium | hard | steps | latency |
|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:3b / v1 / full / T=0 / 10 steps | 1 | 16.3% | 7.0% - 27.9% | - | 0.0% | 0.0% | 46.7% | 1.2 | 3.7s |
| qwen2.5:3b / v1 / full / T=0 / 20 steps | 1 | 16.3% | 7.0% - 27.9% | - | 0.0% | 0.0% | 46.7% | 1.2 | 3.7s |
| qwen2.5:3b / v1 / full / T=0.7 / 20 steps | 3 | 17.8% | 7.8% - 29.5% | 16.3% - 20.9% | 0.0% | 4.8% | 46.7% | 1.3 | 4.0s |
| qwen2.5:3b / v2 / full / T=0 / 10 steps | 1 | 39.5% | 25.6% - 53.5% | - | 64.3% | 14.3% | 40.0% | 5.2 | 14.9s |
| qwen2.5:3b / v2 / full / T=0 / 20 steps | 1 | 39.5% | 25.6% - 53.5% | - | 64.3% | 14.3% | 40.0% | 7.1 | 20.9s |
| qwen2.5:3b / v2 / full / T=0.7 / 20 steps | 3 | 37.2% | 25.6% - 48.8% | 34.9% - 41.9% | 54.8% | 16.7% | 40.0% | 6.0 | 18.6s |
| qwen3:8b / v2 / basic / T=0 / 10 steps | 1 | 44.2% | 30.2% - 58.1% | - | 100.0% | 7.1% | 26.7% | 6.4 | 25.1s |
| qwen3:8b / v2 / basic / T=0 / 20 steps | 1 | 48.8% | 34.9% - 62.8% | - | 100.0% | 14.3% | 33.3% | 7.5 | 29.0s |
| qwen3:8b / v2 / basic / T=0.7 / 20 steps | 3 | 49.6% | 34.9% - 64.3% | 48.8% - 51.2% | 100.0% | 14.3% | 35.6% | 7.7 | 32.9s |
| qwen3:8b / v2 / full / T=0 / 10 steps | 1 | 83.7% | 72.1% - 93.0% | - | 100.0% | 78.6% | 73.3% | 4.6 | 17.7s |
| qwen3:8b / v2 / full / T=0 / 20 steps | 1 | 93.0% | 83.7% - 100.0% | - | 100.0% | 85.7% | 93.3% | 4.7 | 16.6s |
| qwen3:8b / v2 / full / T=0.7 / 20 steps | 3 | 92.2% | 83.7% - 99.2% | 90.7% - 93.0% | 100.0% | 85.7% | 91.1% | 4.7 | 17.3s |
| qwen3:8b / v2 / full / verify-retry / T=0 / 20 steps | 1 | 95.3% | 88.4% - 100.0% | - | 100.0% | 85.7% | 100.0% | 4.7 | 16.5s |
| qwen3:8b / v2 / full / verify-retry / T=0.7 / 20 steps | 3 | 94.6% | 87.6% - 100.0% | 93.0% - 95.3% | 100.0% | 85.7% | 97.8% | 4.7 | 16.6s |
| qwen3:8b / v2 / full / x16 graph / T=0.7 / 20 steps | 3 | 90.7% | 81.4% - 97.7% | 90.7% - 90.7% | 100.0% | 100.0% | 73.3% | 5.1 | 16.7s |
| qwen3:8b / v2 / full / x4 graph / T=0.7 / 20 steps | 3 | 93.0% | 83.7% - 100.0% | 93.0% - 93.0% | 100.0% | 100.0% | 80.0% | 4.9 | 17.1s |

## One-factor comparisons

Configurations that differ in exactly one setting. The CI comes from a paired bootstrap over questions (unpaired when the question sets differ, e.g. graph size).

| changed | from -> to | baseline configuration | accuracy change | 95% CI | test | CI excludes 0 |
|---|---|---|---|---|---|---|
| max_steps | 10 -> 20 | qwen2.5:3b / v1 / full / T=0 / 10 steps | +0.0 pts | +0.0 to +0.0 | paired | no |
| prompt_version | v1 -> v2 | qwen2.5:3b / v1 / full / T=0 / 10 steps | +23.3 pts | +9.3 to +37.2 | paired | yes |
| temperature | 0.0 -> 0.7 | qwen2.5:3b / v1 / full / T=0 / 20 steps | +1.6 pts | +0.0 to +3.9 | paired | no |
| prompt_version | v1 -> v2 | qwen2.5:3b / v1 / full / T=0 / 20 steps | +23.3 pts | +9.3 to +37.2 | paired | yes |
| prompt_version | v1 -> v2 | qwen2.5:3b / v1 / full / T=0.7 / 20 steps | +19.4 pts | +7.0 to +31.8 | paired | yes |
| max_steps | 10 -> 20 | qwen2.5:3b / v2 / full / T=0 / 10 steps | +0.0 pts | +0.0 to +0.0 | paired | no |
| model | qwen2.5:3b -> qwen3:8b | qwen2.5:3b / v2 / full / T=0 / 10 steps | +44.2 pts | +30.2 to +58.1 | paired | yes |
| temperature | 0.0 -> 0.7 | qwen2.5:3b / v2 / full / T=0 / 20 steps | -2.3 pts | -12.4 to +7.8 | paired | no |
| model | qwen2.5:3b -> qwen3:8b | qwen2.5:3b / v2 / full / T=0 / 20 steps | +53.5 pts | +39.5 to +67.4 | paired | yes |
| model | qwen2.5:3b -> qwen3:8b | qwen2.5:3b / v2 / full / T=0.7 / 20 steps | +55.0 pts | +41.9 to +68.2 | paired | yes |
| max_steps | 10 -> 20 | qwen3:8b / v2 / basic / T=0 / 10 steps | +4.7 pts | +0.0 to +11.6 | paired | no |
| toolset | basic -> full | qwen3:8b / v2 / basic / T=0 / 10 steps | +39.5 pts | +25.6 to +53.5 | paired | yes |
| temperature | 0.0 -> 0.7 | qwen3:8b / v2 / basic / T=0 / 20 steps | +0.8 pts | +0.0 to +2.3 | paired | no |
| toolset | basic -> full | qwen3:8b / v2 / basic / T=0 / 20 steps | +44.2 pts | +30.2 to +58.1 | paired | yes |
| toolset | basic -> full | qwen3:8b / v2 / basic / T=0.7 / 20 steps | +42.6 pts | +27.9 to +57.4 | paired | yes |
| max_steps | 10 -> 20 | qwen3:8b / v2 / full / T=0 / 10 steps | +9.3 pts | +2.3 to +18.6 | paired | yes |
| temperature | 0.0 -> 0.7 | qwen3:8b / v2 / full / T=0 / 20 steps | -0.8 pts | -2.3 to +0.0 | paired | no |
| verify | off -> retry | qwen3:8b / v2 / full / T=0 / 20 steps | +2.3 pts | +0.0 to +7.0 | paired | no |
| verify | off -> retry | qwen3:8b / v2 / full / T=0.7 / 20 steps | +2.3 pts | +0.0 to +7.0 | paired | no |
| graph_scale | 1 -> 16 | qwen3:8b / v2 / full / T=0.7 / 20 steps | -1.6 pts | -13.2 to +10.1 | unpaired | no |
| graph_scale | 1 -> 4 | qwen3:8b / v2 / full / T=0.7 / 20 steps | +0.8 pts | -9.3 to +11.6 | unpaired | no |
| temperature | 0.0 -> 0.7 | qwen3:8b / v2 / full / verify-retry / T=0 / 20 steps | -0.8 pts | -2.3 to +0.0 | paired | no |
| graph_scale | 16 -> 4 | qwen3:8b / v2 / full / x16 graph / T=0.7 / 20 steps | +2.3 pts | -9.3 to +14.0 | unpaired | no |
