"""Tag every failed question with likely causes and write a readable failure file.

The tags are a first pass. The credible part is you reading reports/failures_*.md,
checking the tags, and writing up the categories in your own words.

Usage:  python -m harness.failures runs/<run>.json
"""
import argparse
import json
from collections import Counter

from harness.table import REPORTS_DIR, ascii_table, load_run, run_label

# order = priority when choosing one primary cause
TAG_ORDER = ["budget_too_small", "crashed", "invalid_json", "no_lookup", "invented_tool",
             "ignored_tool_result", "hallucinated_entity", "step_limit", "looped", "bad_tool_call",
             "missed_key_tool", "wrong_yes_no", "wrong_number", "incomplete_answer", "extra_items",
             "wrong_items", "no_answer"]


def _min_steps(row, meta):
    if "min_steps" in row:
        return row["min_steps"]
    from domains import get_domain  # older runs did not save it: work it out
    finds = 0 if meta["prompt_version"] == "v1" else len(row["mentions"])
    return get_domain(meta["domain"]).min_steps(row, meta["toolset"]) + finds


def _ignored_tool_result(row):
    """The exact tool returned the right answer, but the model answered something else."""
    a, t = row["agent"], row["template"]
    for c in a["tool_calls"]:
        if c["error_kind"]:
            continue
        p = c["result_preview"]
        if t == "sanctions" and c["tool"] == "sanctions_check":
            want = "true" if row["expected"][0] == "yes" else "false"
            if f'"sanctioned_under_50pct_rule": {want}' in p:
                return True
        if t == "effective_ownership" and c["tool"] == "effective_ownership":
            if f'"effective_pct": {row["expected"][0]}' in p or f'"effective_pct": {round(row["expected"][0], 4)}' in p:
                return True
    return False


def tag_result(row, available_tools, meta=None):
    a, s = row["agent"], row["score"]
    if s["correct"]:
        return []
    tags = []
    if meta and _min_steps(row, meta) > meta["max_steps"]:
        tags.append("budget_too_small")  # the harness, not the model: no perfect agent could finish
    if a["error"]:
        tags.append("crashed")
    if a["unparseable"] and a["final_answer"] is None:
        tags.append("invalid_json")
    if a["hit_step_limit"]:
        tags.append("step_limit")
    if a["repeated_calls"]:
        tags.append("looped")
    if a["tool_errors"]["entity_not_found"] or s["hallucinated"]:
        tags.append("hallucinated_entity")
    if a["tool_errors"]["unknown_tool"]:
        tags.append("invented_tool")
    if a["tool_errors"]["bad_args"] or a["protocol_errors"]:
        tags.append("bad_tool_call")
    if _ignored_tool_result(row):
        tags.append("ignored_tool_result")
    if not any(c["tool"] and not c["error_kind"] for c in a["tool_calls"]):
        tags.append("no_lookup")  # answered (or gave up) without one successful tool call
    key = [t for t in row.get("key_tools", []) if t in available_tools]
    called = {c["tool"] for c in a["tool_calls"]}
    if key and not called & set(key):
        tags.append("missed_key_tool")
    if a["final_answer"] is None:
        tags.append("no_answer")
    elif row["answer_type"] == "bool":
        tags.append("wrong_yes_no")
    elif row["answer_type"] == "number":
        tags.append("wrong_number")
    elif s["precision"] == 1.0 and s["recall"] < 1.0:
        tags.append("incomplete_answer")
    elif s["recall"] == 1.0 and s["precision"] < 1.0:
        tags.append("extra_items")
    else:
        tags.append("wrong_items")
    return tags


def primary(tags):
    for t in TAG_ORDER:
        if t in tags:
            return t
    return None


def failure_rows(run):
    tools = run["meta"]["tools"]
    out = []
    for r in run["results"]:
        tags = tag_result(r, tools, run["meta"])
        if tags:
            out.append((r, tags))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    args = ap.parse_args(argv)
    run = load_run(args.run)
    fails = failure_rows(run)
    n = len(run["results"])
    print(f"Run: {run_label(run['meta'])}  ({run['meta']['run_id']})")
    print(f"Failures: {len(fails)} of {n}\n")

    prim = Counter(primary(t) for _, t in fails)
    anyt = Counter(t for _, ts in fails for t in ts)
    rows = [[t, prim.get(t, 0), anyt.get(t, 0)] for t in TAG_ORDER if anyt.get(t)]
    print(ascii_table(["cause", "primary", "any"], rows))
    by_t = Counter(r["template"] for r, _ in fails)
    print("\n" + ascii_table(["template", "failures"], sorted(by_t.items())))

    md = [f"# Failures: {run_label(run['meta'])}", "",
          f"Run `{run['meta']['run_id']}`: {len(fails)} of {n} questions failed.", "",
          "Tags are automatic first guesses. Read each trace and correct them.", ""]
    for r, tags in fails:
        a, s = r["agent"], r["score"]
        md += [f"## {r['id']} ({r['difficulty']}, {r['template']})", "",
               f"**Q:** {r['question']}", "",
               f"**Expected:** {r['expected_names']}", "",
               f"**Got:** {a['final_answer']}", "",
               f"**Tags:** {', '.join(tags)}  |  F1 {s['f1']:.2f}  |  steps {a['steps']}", ""]
        if s.get("missing"):
            md.append(f"Missing ids: {s['missing']}  ")
        if s.get("extra"):
            md.append(f"Extra ids: {s['extra']}  ")
        if s["hallucinated"]:
            md.append(f"Not in graph: {s['hallucinated']}  ")
        md += ["", "Trace:", ""]
        for c in a["tool_calls"]:
            err = f" [{c['error_kind']}]" if c["error_kind"] else ""
            md.append(f"{c['step']}. `{c['tool']}` {json.dumps(c['args'], ensure_ascii=False)}{err} -> "
                      f"{c['result_preview'][:200]}")
        if a.get("explanation"):
            md += ["", f"Model explanation: {a['explanation']}"]
        md.append("")
    REPORTS_DIR.mkdir(exist_ok=True)
    path = REPORTS_DIR / f"failures_{run['meta']['run_id']}.md"
    path.write_text("\n".join(md), encoding="utf-8")
    print(f"\nWrote {path}")


if __name__ == "__main__":
    main()
