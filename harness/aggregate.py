"""Group runs by configuration, put 95% confidence intervals on every number, and test
every one-factor comparison (two configurations that differ in exactly one setting).

Usage:  python -m harness.aggregate                (all real runs)
        python -m harness.aggregate --temperature 0.7
        python -m harness.aggregate --include-mock

Accuracy CI: bootstrap over questions, using each question's mean over the seeds.
Seed range: lowest and highest accuracy across the seeds (run-to-run variation).
Comparison CI: paired bootstrap when both configurations answered the same questions,
otherwise an unpaired bootstrap (e.g. different graph sizes). If the CI excludes 0,
the difference is unlikely to be noise from the choice of questions.
"""
import argparse
import json
import random
from collections import defaultdict

from harness.stats import bootstrap_ci, paired_diff_ci
from harness.table import REPORTS_DIR, RUNS_DIR, ascii_table, md_table, pct

FACTORS = ["model", "prompt_version", "toolset", "verify", "graph_scale", "max_steps", "temperature",
           "json_mode"]
DEFAULTS = {"verify": "off", "graph_scale": 1, "json_mode": False}


def config_of(meta):
    return tuple((f, meta.get(f, DEFAULTS.get(f))) for f in FACTORS)


def label(cfg):
    c = dict(cfg)
    s = f"{c['model']} / {c['prompt_version']} / {c['toolset']}"
    if c["verify"] != "off":
        s += f" / verify-{c['verify']}"
    if c["graph_scale"] != 1:
        s += f" / x{c['graph_scale']} graph"
    s += f" / T={c['temperature']:g} / {c['max_steps']} steps"
    return s


def unpaired_diff_ci(a, b, n_boot=10000, seed=0):
    rng = random.Random(seed)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    diffs = sorted(sum(b[rng.randrange(len(b))] for _ in b) / len(b) -
                   sum(a[rng.randrange(len(a))] for _ in a) / len(a) for _ in range(n_boot))
    return mb - ma, diffs[int(0.025 * n_boot)], diffs[int(0.975 * n_boot) - 1]


def load_groups(include_mock=False, temperature=None):
    groups = defaultdict(list)
    for p in sorted(RUNS_DIR.glob("*.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        m = r["meta"]
        if m.get("subset") or m.get("interrupted"):
            continue
        if not include_mock and m["model"].startswith("mock-"):
            continue
        if temperature is not None and float(m.get("temperature") or 0) != temperature:
            continue
        groups[config_of(m)].append(r)
    return groups


def per_question(runs, key="correct"):
    """Question id -> mean score over the runs (seeds) of one configuration."""
    ids = [q["id"] for q in runs[0]["results"]]
    vals = {i: [] for i in ids}
    for r in runs:
        for q in r["results"]:
            if q["id"] in vals:
                vals[q["id"]].append(float(q["score"][key]))
    return {i: sum(v) / len(v) for i, v in vals.items() if v}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--include-mock", action="store_true")
    ap.add_argument("--temperature", type=float, default=None, help="only runs at this temperature")
    args = ap.parse_args(argv)
    groups = load_groups(args.include_mock, args.temperature)
    if not groups:
        print("No complete runs found in runs/.")
        return

    rows, stats = [], {}
    for cfg, runs in sorted(groups.items(), key=lambda kv: label(kv[0])):
        pq = per_question(runs)
        vals = list(pq.values())
        acc = sum(vals) / len(vals)
        lo, hi = bootstrap_ci(vals)
        accs = [r["summary"]["accuracy"] for r in runs]
        by_d = {}
        for d in ("easy", "medium", "hard"):
            dv = [pq[q["id"]] for q in runs[0]["results"] if q["difficulty"] == d and q["id"] in pq]
            by_d[d] = sum(dv) / len(dv) if dv else None
        steps = sum(r["summary"]["mean_steps"] for r in runs) / len(runs)
        lat = sum(r["summary"]["mean_latency_s"] for r in runs) / len(runs)
        stats[cfg] = {"pq": pq, "qsha": runs[0]["meta"]["questions_sha"]}
        rows.append([label(cfg), len(runs), pct(acc), f"{pct(lo)} - {pct(hi)}",
                     f"{pct(min(accs))} - {pct(max(accs))}" if len(runs) > 1 else "-",
                     *[pct(by_d[d]) if by_d[d] is not None else "-" for d in ("easy", "medium", "hard")],
                     f"{steps:.1f}", f"{lat:.1f}s"])
    headers = ["configuration", "runs", "accuracy", "95% CI (questions)", "seed range", "easy", "medium",
               "hard", "steps", "latency"]
    print(ascii_table(headers, rows))

    comps = []
    cfgs = list(stats)
    for i, a in enumerate(cfgs):
        for b in cfgs[i + 1:]:
            diff = [f for (f, va), (_, vb) in zip(a, b) if va != vb]
            if len(diff) != 1:
                continue
            A, B = stats[a], stats[b]
            if A["qsha"] == B["qsha"]:
                ids = [q for q in A["pq"] if q in B["pq"]]
                d, lo, hi = paired_diff_ci([A["pq"][q] for q in ids], [B["pq"][q] for q in ids])
                kind = "paired"
            else:
                d, lo, hi = unpaired_diff_ci(list(A["pq"].values()), list(B["pq"].values()))
                kind = "unpaired"
            sig = "yes" if lo > 0 or hi < 0 else "no"
            comps.append([diff[0], f"{dict(a)[diff[0]]} -> {dict(b)[diff[0]]}", label(a),
                          f"{100 * d:+.1f} pts", f"{100 * lo:+.1f} to {100 * hi:+.1f}", kind, sig])
    ch = ["changed", "from -> to", "baseline configuration", "accuracy change", "95% CI", "test",
          "CI excludes 0"]
    if comps:
        print("\nOne-factor comparisons\n" + ascii_table(ch, comps))

    REPORTS_DIR.mkdir(exist_ok=True)
    path = REPORTS_DIR / "aggregate.md"
    md = ["# Aggregate results", "",
          "Accuracy averages each question over the seeds. The 95% CI comes from a bootstrap over "
          "questions. The seed range is the lowest and highest single-run accuracy.", "",
          md_table(headers, rows), ""]
    if comps:
        md += ["## One-factor comparisons", "",
               "Configurations that differ in exactly one setting. The CI comes from a paired bootstrap "
               "over questions (unpaired when the question sets differ, e.g. graph size).", "",
               md_table(ch, comps), ""]
    path.write_text("\n".join(md), encoding="utf-8")
    print(f"\nWrote {path}")


if __name__ == "__main__":
    main()
