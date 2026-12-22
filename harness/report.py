"""Results table across every saved run (README-ready Markdown).

Usage:  python -m harness.report            (all runs)
        python -m harness.report --real     (skip mock-* runs)
"""
import argparse
import json

from harness.table import REPORTS_DIR, RUNS_DIR, ascii_table, md_table, pct

HEADERS = ["model", "prompt", "tools", "check", "nodes", "T", "seed", "max steps", "json", "n", "accuracy", "F1", "easy", "medium", "hard",
           "strict JSON", "steps", "halluc.", "latency"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--real", action="store_true", help="leave out mock-* runs")
    ap.add_argument("--all", action="store_true", help="include --limit/--only smoke-test runs")
    args = ap.parse_args(argv)
    runs = []
    for p in sorted(RUNS_DIR.glob("*.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        if args.real and r["meta"]["model"].startswith("mock-"):
            continue
        if r["meta"].get("subset") and not args.all:
            continue
        runs.append(r)
    if not runs:
        print("No runs found in runs/.")
        return
    rows = []
    for r in runs:
        m, s = r["meta"], r["summary"]
        bd = s["by_difficulty"]
        acc = lambda d: pct(bd[d]["accuracy"]) if d in bd else "-"
        halluc = s["entity_not_found"] + s["hallucinated_answer_items"]
        t = m.get("temperature") or 0
        rows.append([m["model"], m["prompt_version"], m["toolset"], m.get("verify", "off"), m.get("graph_nodes", 132),
                     f"{t:g}", m.get("seed") if t else "-", m["max_steps"], "yes" if m["json_mode"] else "no",
                     s["n"], pct(s["accuracy"]), f"{s['mean_f1']:.3f}", acc("easy"), acc("medium"),
                     acc("hard"), pct(s["strict_json_rate"]), f"{s['mean_steps']:.1f}", halluc,
                     f"{s['mean_latency_s']:.1f}s"])
    print(ascii_table(HEADERS, rows))
    REPORTS_DIR.mkdir(exist_ok=True)
    path = REPORTS_DIR / "results_table.md"
    path.write_text("# Results\n\n" + md_table(HEADERS, rows) + "\n\n"
                    "halluc. = tool calls on entities that do not exist + answer items not in the graph.\n",
                    encoding="utf-8")
    print(f"\nWrote {path}")


if __name__ == "__main__":
    main()
