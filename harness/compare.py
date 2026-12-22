"""Compare two runs and flag regressions (questions that got worse).

Usage:  python -m harness.compare runs/<before>.json runs/<after>.json
"""
import argparse

from harness.failures import primary, tag_result
from harness.table import REPORTS_DIR, ascii_table, load_run, md_table, pct, run_label

METRICS = [("accuracy", pct), ("mean_f1", "{:.3f}".format), ("strict_json_rate", pct),
           ("answered_rate", pct), ("mean_steps", "{:.2f}".format), ("step_limit_hits", str),
           ("invalid_tool_calls", str), ("entity_not_found", str),
           ("hallucinated_answer_items", str), ("repeated_calls", str),
           ("mean_latency_s", "{:.2f}".format)]


def delta(a, b, fmt):
    d = b - a
    if fmt is pct:
        return f"{100 * d:+.1f} pts"
    return f"{d:+.3f}" if isinstance(d, float) else f"{d:+d}"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("before")
    ap.add_argument("after")
    args = ap.parse_args(argv)
    A, B = load_run(args.before), load_run(args.after)
    la, lb = run_label(A["meta"]), run_label(B["meta"])
    warnings = []
    if A["meta"]["questions_sha"] != B["meta"]["questions_sha"]:
        warnings.append("The two runs used DIFFERENT question sets. The comparison is not like for like.")
    if A["meta"].get("subset") or B["meta"].get("subset"):
        warnings.append("At least one run used --limit/--only. Only shared questions are compared.")

    ra = {r["id"]: r for r in A["results"]}
    rb = {r["id"]: r for r in B["results"]}
    shared = [i for i in ra if i in rb]

    summary_rows = []
    for key, fmt in METRICS:
        a, b = A["summary"][key], B["summary"][key]
        summary_rows.append([key, fmt(a), fmt(b), delta(a, b, fmt)])
    diff_rows = []
    for d in ["easy", "medium", "hard"]:
        ga, gb = A["summary"]["by_difficulty"].get(d), B["summary"]["by_difficulty"].get(d)
        if ga and gb:
            diff_rows.append([d, pct(ga["accuracy"]), pct(gb["accuracy"]),
                              delta(ga["accuracy"], gb["accuracy"], pct)])

    regressions, improvements = [], []
    for i in shared:
        a, b = ra[i], rb[i]
        fa, fb = a["score"]["f1"], b["score"]["f1"]
        if (a["score"]["correct"] and not b["score"]["correct"]) or fb < fa - 1e-9:
            cause = primary(tag_result(b, B["meta"]["tools"], B["meta"])) or "-"
            regressions.append([i, b["difficulty"], b["template"], f"{fa:.2f} -> {fb:.2f}", cause])
        elif (b["score"]["correct"] and not a["score"]["correct"]) or fb > fa + 1e-9:
            improvements.append([i, b["difficulty"], b["template"], f"{fa:.2f} -> {fb:.2f}"])

    print(f"BEFORE: {la}  ({A['meta']['run_id']})")
    print(f"AFTER:  {lb}  ({B['meta']['run_id']})")
    for w in warnings:
        print("WARNING: " + w)
    print("\n" + ascii_table(["metric", "before", "after", "change"], summary_rows))
    print("\n" + ascii_table(["difficulty", "before", "after", "change"], diff_rows))
    print(f"\nRegressions ({len(regressions)}): questions that got worse")
    print(ascii_table(["id", "difficulty", "template", "F1", "likely cause (after)"], regressions)
          if regressions else "  none")
    print(f"\nImprovements ({len(improvements)})")
    print(ascii_table(["id", "difficulty", "template", "F1"], improvements) if improvements else "  none")

    md = [f"# Comparison", "", f"- **Before:** {la} (`{A['meta']['run_id']}`)",
          f"- **After:** {lb} (`{B['meta']['run_id']}`)", ""]
    md += [f"> WARNING: {w}" for w in warnings]
    md += ["", md_table(["metric", "before", "after", "change"], summary_rows), "",
           md_table(["difficulty", "before", "after", "change"], diff_rows), "",
           f"## Regressions ({len(regressions)})", ""]
    md += [md_table(["id", "difficulty", "template", "F1", "likely cause (after)"], regressions)
           if regressions else "None."]
    md += ["", f"## Improvements ({len(improvements)})", ""]
    md += [md_table(["id", "difficulty", "template", "F1"], improvements) if improvements else "None."]
    REPORTS_DIR.mkdir(exist_ok=True)
    path = REPORTS_DIR / f"compare_{A['meta']['run_id']}__vs__{B['meta']['run_id']}.md"
    path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nWrote {path}")


if __name__ == "__main__":
    main()
