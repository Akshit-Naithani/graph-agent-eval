"""Bootstrap confidence intervals.

Two sources of uncertainty, kept separate:
  1. Only 43 questions: resample the questions (bootstrap). Works even for one run.
  2. Run-to-run sampling (temperature > 0): repeat with different seeds; each question's
     score becomes its average over the seeds before the question bootstrap.
Comparisons between two configurations are PAIRED: both answered the same questions, so
we resample questions and recompute the difference each time.
"""
import random


def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def bootstrap_ci(values, n_boot=10000, alpha=0.05, seed=0):
    """95% percentile interval for the mean of per-question values."""
    if not values:
        return (0.0, 0.0)
    rng, k = random.Random(seed), len(values)
    means = sorted(_mean([values[rng.randrange(k)] for _ in range(k)]) for _ in range(n_boot))
    return (means[int(alpha / 2 * n_boot)], means[int((1 - alpha / 2) * n_boot) - 1])


def paired_diff_ci(a, b, n_boot=10000, alpha=0.05, seed=0):
    """CI for mean(b) - mean(a), where a[i] and b[i] are the same question."""
    assert len(a) == len(b)
    d = [y - x for x, y in zip(a, b)]
    lo, hi = bootstrap_ci(d, n_boot, alpha, seed)
    return _mean(d), lo, hi
