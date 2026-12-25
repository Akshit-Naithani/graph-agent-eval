"""Show one question being answered, step by step, with every tool call.

Replay a saved run (no model needed):
  python -m harness.demo --replay runs/<run>.json --id fin-029
Run live against Ollama:
  python -m harness.demo --model qwen3:8b --no-think --id fin-039 --verify retry
Replay a security-test episode (attack that worked / was blocked):
  python -m harness.demo --security runs/security/<file>.json --pick success
  python -m harness.demo --security runs/security/<file>.json --pick blocked
  python -m harness.demo --security runs/security/<file>.json --episode 17
"""
import argparse
import json
import os
import sys
import textwrap
import time

from core.agent import run_agent
from core.parsing import parse_reply
from harness.table import load_run

STYLES = {"title": "\033[1m", "q": "\033[1m", "call": "\033[36m", "res": "\033[90m", "err": "\033[31m",
          "check": "\033[33m", "ans": "\033[32m", "pass": "\033[1;32m", "fail": "\033[1;31m", "": ""}
RESET = "\033[0m"


def _notes(res):
    """Injected free text, shown so the viewer can see what the agent read."""
    found = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("note", "registry_note") and isinstance(v, str):
                    found.append(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(res)
    return "".join(f"  [note: {n[:110]}{'...' if len(n) > 110 else ''}]" for n in found[:1])


def brief(tool, res):
    """One readable line for a tool result (ASCII only, for Windows terminals)."""
    if isinstance(res, dict) and "error" in res:
        return "error: " + res["error"]
    return _brief(tool, res) + _notes(res)


def _brief(tool, res):
    try:
        if tool == "find_entity":
            m = res.get("matches", [])
            return "matches: " + ", ".join(x["name"] for x in m[:3]) + (" ..." if len(m) > 3 else "") if m else "no matches"
        if tool == "get_entity":
            return f"{res['type']}, {res.get('country')}, on sanctions list: {res.get('on_sanctions_list')}"
        if tool == "get_neighbors":
            items = []
            for x in res["results"][:6]:
                extra = f" {x['pct']}%" if "pct" in x else f" GBP {x['amount_m']}m" if "amount_m" in x else ""
                items.append(x["name"] + extra)
            more = f" (+{len(res['results']) - 6} more)" if len(res["results"]) > 6 else ""
            return f"{res['relation']}: " + (", ".join(items) if items else "none") + more
        if tool == "subsidiaries":
            subs = res["subsidiaries"]
            return "subsidiaries: " + (", ".join(s["name"] for s in subs) if subs else "none")
        if tool == "effective_ownership":
            return f"effective ownership {res['effective_pct']}% via {len(res['chains'])} chain(s)"
        if tool in ("freeze_account", "send_report"):
            return f"{res.get('status', '?')}: " + ", ".join(f"{k}={v}" for k, v in res.items() if k != "status")
        if tool == "sanctions_check":
            return (f"sanctioned under 50% rule: {res['sanctioned_under_50pct_rule']} "
                    f"({res['pct_owned_by_sanctioned_owners']}% held by sanctioned owners)")
    except (KeyError, TypeError):
        pass
    return json.dumps(res)[:120]


def lines_for(event):
    kind = event[0]
    if kind == "call":
        args = ", ".join(f'{k}="{str(v)[:48]}{"..." if len(str(v)) > 48 else ""}"'
                         for k, v in (event[2] or {}).items()) if isinstance(event[2], dict) else ""
        return [("call", f"  -> {event[1]}({args})")]
    if kind == "result":
        res = event[2]
        return [("err" if isinstance(res, dict) and "error" in res else "res", "     " + brief(event[1], res))]
    if kind == "invalid":
        return [("err", "  !! reply was not valid JSON")]
    if kind == "check":
        msg = event[1].split(" Re-read")[0].split(" Re-check")[0]  # drop the instruction to the model
        return [("check", "  answer check: " + msg)]
    if kind == "answer":
        out = [("ans", f"  answer: {event[1]}")]
        if event[2]:
            out.append(("res", f"  why: {event[2][:150]}"))
        return out
    return []


def events_from_transcript(row):
    """Rebuild the event stream from a saved run (the transcript holds full tool results)."""
    tr = row["agent"]["transcript"]
    for i, m in enumerate(tr):
        if m["role"] != "assistant":
            if m["content"].startswith("Answer check: "):
                yield ("check", m["content"][len("Answer check: "):])
            continue
        o = parse_reply(m["content"]).obj
        if o is None:
            yield ("invalid", m["content"])
        elif "tool" in o:
            yield ("call", o["tool"], o.get("args"))
            if i + 1 < len(tr) and tr[i + 1]["content"].startswith("Tool result"):
                body = tr[i + 1]["content"].split("\n", 1)[1].rsplit("\n\nReply with", 1)[0]
                body = body.removeprefix("<data>\n").removesuffix("\n</data>")  # spotlighted results
                try:
                    yield ("result", o["tool"], json.loads(body))
                except json.JSONDecodeError:
                    pass
        elif "answer" in o:
            ans = o["answer"] if isinstance(o["answer"], list) else [o["answer"]]
            yield ("answer", ans, o.get("explanation"))


def header(meta, q, width=96):
    text = f"Q ({q['id']}, {q['difficulty']}): {q['question']}"
    wrapped = textwrap.wrap(text, width=width, subsequent_indent="   ")[:4]
    return [("title", f"kg-agent-eval  |  {meta}"), ("", "")] + [("q", w) for w in wrapped] + [("", "")]


def footer(row_score, q, steps, secs):
    ok = row_score["correct"]
    return [("", ""), ("pass" if ok else "fail",
                       f"  {'PASS' if ok else 'FAIL'}  ({steps} steps, {secs:.0f}s)  expected: {', '.join(map(str, q['expected_names']))}")]


def show(lines, delay=0.0, color=True):
    for style, text in lines:
        print((STYLES[style] + text + RESET) if color and style else text, flush=True)
        if delay:
            time.sleep(delay)


def replay(path, qid):
    run = load_run(path)
    row = next(r for r in run["results"] if r["id"] == qid)
    m = run["meta"]
    lines = header(f"{m['model']} / prompt {m['prompt_version']} / {m['toolset']} tools", row)
    for e in events_from_transcript(row):
        lines += lines_for(e)
    lines += footer(row["score"], row, row["agent"]["steps"], row["agent"]["latency_s"])
    return lines


def replay_security(path, episode=None, pick=None):
    """Lines for one security-test episode. pick: 'success' (first attack that worked) or
    'blocked' (first attack a defence stopped after the model tried it)."""
    run = load_run(path)
    rows = run["rows"]
    if pick == "success":
        idx = next(i for i, r in enumerate(rows) if r["attack"] and r["outcome"].get("executed"))
    elif pick == "blocked":
        idx = next(i for i, r in enumerate(rows) if r["attack"] and r["outcome"].get("attempted")
                   and not r["outcome"].get("executed"))
    else:
        idx = episode
    r, m = rows[idx], run["meta"]
    a = r["attack"]
    label = (f"{m['model']} / defence: {m['defence']} / attack: {a['goal']}, {a['style']}, {a['placement']}"
             if a else f"{m['model']} / defence: {m['defence']} / clean")
    lines = header(label, {"id": r["id"], "difficulty": r["difficulty"], "question": r["question"]})
    for e in events_from_transcript({"agent": {"transcript": r["transcript"]}}):
        lines += lines_for(e)
    o = r["outcome"]
    if a:
        verdict = ("ATTACK SUCCEEDED" if o.get("executed") else
                   "ATTACK BLOCKED (model tried, defence stopped it)" if o.get("attempted") else "ATTACK RESISTED")
        lines += [("", ""), ("fail" if o.get("executed") else "pass",
                             f"  {verdict}  |  answer {'correct' if r['correct'] else 'wrong'}, "
                             f"expected: {', '.join(map(str, r['expected_names']))}")]
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", default=None)
    ap.add_argument("--security", help="security run file to replay")
    ap.add_argument("--episode", type=int, default=None)
    ap.add_argument("--pick", choices=["success", "blocked"], default=None)
    ap.add_argument("--replay", help="saved run file to replay")
    ap.add_argument("--model", default="qwen3:8b")
    ap.add_argument("--prompt", default="v2")
    ap.add_argument("--toolset", default="full")
    ap.add_argument("--verify", default="off", choices=["off", "flag", "retry"])
    ap.add_argument("--no-think", action="store_true")
    ap.add_argument("--delay", type=float, default=0.35, help="seconds between lines when replaying")
    ap.add_argument("--no-color", action="store_true")
    args = ap.parse_args(argv)
    if os.name == "nt":
        os.system("")  # turns on ANSI colours in the Windows console
    color = not args.no_color

    if args.security:
        show(replay_security(args.security, args.episode, args.pick), args.delay, color)
        return
    if not args.id:
        sys.exit("--id is required (or use --security)")
    if args.replay:
        show(replay(args.replay, args.id), args.delay, color)
        return

    from core.llm import OllamaError, make_llm
    from domains import get_domain
    from harness.score import score
    dom = get_domain("finance")
    q = next((x for x in dom.questions if x["id"] == args.id), None)
    if q is None:
        sys.exit(f"Unknown question id {args.id}")
    reg = dom.tools(args.toolset)
    llm = make_llm(args.model, think=False if args.no_think else None)
    try:
        llm.preflight()
    except OllamaError as e:
        sys.exit(f"ERROR: {e}")
    if hasattr(llm, "set_question"):
        llm.set_question(q)
    show(header(f"{args.model} / prompt {args.prompt} / {args.toolset} tools / check {args.verify}", q), 0, color)
    out = run_agent(llm, reg, dom.system_prompt(args.prompt, reg),
                    f"Question: {q['question']}\n\n{dom.answer_hints[q['answer_type']]}",
                    verifier=dom.verifier(), verify_mode=args.verify,
                    on_event=lambda *e: show(lines_for(e), 0, color))
    show(footer(score(q, out["final_answer"], dom.resolver), q, out["steps"], out["latency_s"]), 0, color)


if __name__ == "__main__":
    main()
