"""Run the agent on every test question, score it, and save the run.

Examples:
  python -m harness.run_eval --model mock-oracle
  python -m harness.run_eval --model qwen2.5:3b --prompt v1
  python -m harness.run_eval --model qwen3:8b --prompt v2 --no-think
  python -m harness.run_eval --model qwen3:8b --prompt v2 --no-think --toolset basic
  python -m harness.run_eval --model qwen3:8b --prompt v2 --no-think --verify retry
  python -m harness.run_eval --model qwen3:8b --prompt v2 --no-think --temperature 0.7 --seeds 1,2,3
  python -m harness.run_eval --model qwen3:8b --prompt v2 --no-think --graph-scale 4
  python -m harness.run_eval --model qwen2.5:3b --limit 5        (quick smoke test)

Each seed is saved as its own run file. harness.aggregate groups them and reports
confidence intervals.
"""
import argparse
import json
import platform
import re
import subprocess
import sys
from datetime import datetime

from core.agent import run_agent
from core.graph_io import text_sha
from core.llm import OllamaError, make_llm
from domains import get_domain
from harness.metrics import summarize
from harness.score import score
from harness.stats import bootstrap_ci
from harness.table import ROOT, RUNS_DIR, ascii_table, pct


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, timeout=5).stdout.strip() or None
    except Exception:
        return None


def print_summary(s):
    lo, hi = s.get("accuracy_ci95", (None, None))
    ci = f"  (95% CI over questions {pct(lo)} to {pct(hi)})" if lo is not None else ""
    rows = [["accuracy (exact)", pct(s["accuracy"]) + ci],
            ["mean F1", f"{s['mean_f1']:.3f}"],
            ["mean precision / recall", f"{s['mean_precision']:.3f} / {s['mean_recall']:.3f}"],
            ["strict JSON replies", pct(s["strict_json_rate"])],
            ["recoverable JSON replies", pct(s["recovered_json_rate"])],
            ["questions answered", pct(s["answered_rate"])],
            ["mean steps", f"{s['mean_steps']:.2f}"],
            ["step-limit hits", s["step_limit_hits"]],
            ["invalid tool calls", s["invalid_tool_calls"]],
            ["entity-not-found calls", s["entity_not_found"]],
            ["hallucinated answer items", s["hallucinated_answer_items"]],
            ["repeated tool calls", s["repeated_calls"]],
            ["answer-check flags", s["verifier_flags"]],
            ["mean / p95 latency", f"{s['mean_latency_s']:.2f}s / {s['p95_latency_s']:.2f}s"]]
    print("\n" + ascii_table(["metric", "value"], rows))
    print("\n" + ascii_table(["difficulty", "n", "accuracy", "mean F1"],
                             [[d, g["n"], pct(g["accuracy"]), f"{g['mean_f1']:.3f}"]
                              for d, g in s["by_difficulty"].items()]))
    print("\n" + ascii_table(["template", "n", "accuracy", "mean F1"],
                             [[t, g["n"], pct(g["accuracy"]), f"{g['mean_f1']:.3f}"]
                              for t, g in s["by_template"].items()]))


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--domain", default="finance")
    ap.add_argument("--graph-scale", type=int, default=1, help="1 = 132 nodes, 4 = 504, 16 = 1992")
    ap.add_argument("--model", required=True, help="Ollama model tag, or mock-oracle / mock-noisy")
    ap.add_argument("--prompt", default="v1", help="prompt version (v1, v2)")
    ap.add_argument("--toolset", default="full", choices=["full", "basic"])
    ap.add_argument("--verify", default="off", choices=["off", "flag", "retry"],
                    help="answer check: flag = record contradictions; retry = also give one more chance")
    ap.add_argument("--max-steps", type=int, default=20)
    ap.add_argument("--limit", type=int, default=None, help="only run the first N questions")
    ap.add_argument("--only", default=None, help="comma-separated question ids, e.g. fin-001,fin-030")
    ap.add_argument("--json-mode", action="store_true", help="ask Ollama to force valid JSON output")
    ap.add_argument("--no-think", action="store_true", help="turn off thinking (for Qwen3-style models)")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--top-p", type=float, default=None)
    ap.add_argument("--num-ctx", type=int, default=8192)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--seeds", default=None, help="comma-separated seeds: one saved run per seed")
    ap.add_argument("--tag", default="", help="free-text label saved with the run")
    ap.add_argument("--no-save", action="store_true", help="do not write a run file (used by CI)")
    ap.add_argument("--fail-under", type=float, default=None,
                    help="exit with an error if accuracy is below this (e.g. 1.0 for mock-oracle in CI)")
    return ap.parse_args(argv)


def run_once(args, dom, llm, registry, sys_prompt, questions, budget, seed, engine_version):
    if hasattr(llm, "options"):
        llm.options["seed"] = seed
    verifier = dom.verifier() if args.verify != "off" else None
    started = datetime.now()
    scale = f"_x{args.graph_scale}" if args.graph_scale != 1 else ""
    run_id = f"{started:%Y%m%d-%H%M%S}_{args.domain}{scale}_{args.model}_{args.prompt}_{args.toolset}"
    if args.verify != "off":
        run_id += f"_verify-{args.verify}"
    if args.json_mode:
        run_id += "_json"
    if args.temperature:
        run_id += f"_t{args.temperature:g}_s{seed}"
    run_id = re.sub(r"[^A-Za-z0-9._-]+", "-", run_id)  # ':' is not allowed in Windows file names
    meta = {"run_id": run_id, "timestamp": started.isoformat(timespec="seconds"),
            "domain": args.domain, "graph_scale": args.graph_scale, "graph_nodes": dom.G.number_of_nodes(),
            "model": args.model, "prompt_version": args.prompt,
            "prompt_sha": text_sha(sys_prompt), "toolset": args.toolset, "tools": registry.names(),
            "verify": args.verify, "max_steps": args.max_steps, "json_mode": args.json_mode,
            "think": False if args.no_think else None, "temperature": args.temperature,
            "top_p": args.top_p, "num_ctx": args.num_ctx, "seed": seed,
            "graph_sha": dom.graph_sha, "questions_sha": dom.questions_sha,
            "n_questions": len(questions), "subset": bool(args.only or args.limit),
            "git_commit": git_commit(), "engine_version": engine_version,
            "python": platform.python_version(), "platform": platform.platform(), "tag": args.tag}

    print(f"\nRun {run_id}: {len(questions)} questions, model={args.model}, prompt={args.prompt}, "
          f"toolset={args.toolset}, verify={args.verify}, graph={meta['graph_nodes']} nodes, "
          f"temperature={args.temperature}, seed={seed}")
    rows, interrupted = [], False
    try:
        for i, q in enumerate(questions, 1):
            if hasattr(llm, "set_question"):
                llm.set_question(q)
            user_msg = f"Question: {q['question']}\n\n{dom.answer_hints[q['answer_type']]}"
            agent = run_agent(llm, registry, sys_prompt, user_msg, max_steps=args.max_steps,
                              verifier=verifier, verify_mode=args.verify)
            sc = score(q, agent["final_answer"], dom.resolver)
            rows.append({**q, "min_steps": budget[q["id"]], "agent": agent, "score": sc})
            status = "PASS" if sc["correct"] else "FAIL"
            note = (" (step limit)" if agent["hit_step_limit"] else f" ({agent['error']})" if agent["error"]
                    else "")
            if agent["verifier"]:
                note += f" [check: {len(agent['verifier'])} flag{'s' if len(agent['verifier']) > 1 else ''}]"
            print(f"[{i:>2}/{len(questions)}] {q['id']} {q['difficulty']:<6} {q['template']:<21} "
                  f"{status}  f1={sc['f1']:.2f}  steps={agent['steps']:>2}  {agent['latency_s']:6.1f}s{note}",
                  flush=True)
    except KeyboardInterrupt:
        interrupted = True
        print("\nInterrupted: saving the questions finished so far.")

    if not rows:
        print("No questions finished; nothing saved.")
        return None, True
    meta["interrupted"] = interrupted
    meta["duration_s"] = round((datetime.now() - started).total_seconds(), 1)
    summary = summarize(rows)
    summary["accuracy_ci95"] = bootstrap_ci([float(r["score"]["correct"]) for r in rows])
    print_summary(summary)
    if not args.no_save:
        RUNS_DIR.mkdir(exist_ok=True)
        out = RUNS_DIR / f"{run_id}.json"
        out.write_text(json.dumps({"meta": meta, "system_prompt": sys_prompt, "summary": summary,
                                   "results": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"\nSaved run to {out}")
    print(f"Duration: {meta['duration_s']}s")
    return summary, interrupted


def main(argv=None):
    args = parse_args(argv)
    dom = get_domain(args.domain, scale=args.graph_scale)
    registry = dom.tools(args.toolset)
    sys_prompt = dom.system_prompt(args.prompt, registry)
    questions = dom.questions
    if args.only:
        wanted = set(args.only.split(","))
        questions = [q for q in questions if q["id"] in wanted]
    if args.limit:
        questions = questions[:args.limit]

    finds = 0 if args.prompt == "v1" else 1  # v2 asks for one find_entity per name
    budget = {q["id"]: dom.min_steps(q, args.toolset) + finds * len(q["mentions"]) for q in questions}
    too_tight = [i for i, b in budget.items() if b > args.max_steps]
    if too_tight:
        print(f"WARNING: {len(too_tight)} questions need more than --max-steps={args.max_steps} steps even "
              f"for a perfect agent: {', '.join(too_tight)}")

    seeds = [int(s) for s in args.seeds.split(",")] if args.seeds else [args.seed]
    if len(seeds) > 1 and args.temperature == 0:
        print("NOTE: at temperature 0 the model is (almost) deterministic, so different seeds give "
              "near-identical runs. Use --temperature 0.7 to measure run-to-run variation.")

    llm = make_llm(args.model, host=args.host, json_mode=args.json_mode,
                   think=False if args.no_think else None, temperature=args.temperature,
                   top_p=args.top_p, seed=seeds[0], num_ctx=args.num_ctx)
    print("Checking Ollama and loading the model (the first load can take a minute)...", flush=True)
    try:
        engine_version = llm.preflight()
    except OllamaError as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    summaries = []
    for seed in seeds:
        summary, interrupted = run_once(args, dom, llm, registry, sys_prompt, questions, budget, seed,
                                        engine_version)
        if summary:
            summaries.append(summary)
        if interrupted:
            break
    if args.fail_under is not None:
        worst = min((s["accuracy"] for s in summaries), default=0.0)
        if worst < args.fail_under:
            print(f"FAIL: accuracy {worst:.3f} is below --fail-under {args.fail_under}")
            sys.exit(1)
        print(f"OK: accuracy {worst:.3f} >= {args.fail_under}")


if __name__ == "__main__":
    main()
