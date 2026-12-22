"""Run the full experiment plan unattended. Safe to stop and restart: finished runs are skipped.

  python -m harness.experiments --list              show the plan and what is already done
  python -m harness.experiments                     run everything not yet done
  python -m harness.experiments --only repeats      one phase: repeats, verify, scale

Phases
  repeats  the four main configurations at temperature 0.7, seeds 1-3 (run-to-run variation)
  verify   Qwen3-8B full tools with the answer check (retry), temperature 0 and seeds 1-3
  scale    Qwen3-8B full tools on 504- and 1,992-node graphs, temperature 0.7, seeds 1-3
Then:  python -m harness.aggregate
"""
import argparse
import json
import time

from harness import run_eval
from harness.table import RUNS_DIR

T = 0.7
SEEDS = [1, 2, 3]
Q8 = ["--model", "qwen3:8b", "--prompt", "v2", "--no-think"]
Q3 = ["--model", "qwen2.5:3b"]

PLAN = {
    "repeats": [Q3 + ["--prompt", "v1"], Q3 + ["--prompt", "v2"], Q8, Q8 + ["--toolset", "basic"]],
    "verify": [Q8 + ["--verify", "retry"]],
    "scale": [Q8 + ["--graph-scale", "4"], Q8 + ["--graph-scale", "16"]],
}
TEMPERATURE = {"repeats": [T], "verify": [0.0, T], "scale": [T]}


def jobs(phase):
    for base in PLAN[phase]:
        for temp in TEMPERATURE[phase]:
            if temp == 0:
                yield base + ["--temperature", "0"]
            else:
                for s in SEEDS:
                    yield base + ["--temperature", str(temp), "--seeds", str(s)]


def key_of(args):
    a = run_eval.parse_args(args)
    seed = int(a.seeds) if a.seeds else a.seed
    return (a.model, a.prompt, a.toolset, a.verify, a.graph_scale, a.max_steps, float(a.temperature),
            seed if a.temperature else None)


def done_keys():
    keys = set()
    for p in RUNS_DIR.glob("*.json"):
        m = json.loads(p.read_text(encoding="utf-8"))["meta"]
        if m.get("subset") or m.get("interrupted"):
            continue
        t = float(m.get("temperature") or 0)
        keys.add((m["model"], m["prompt_version"], m["toolset"], m.get("verify", "off"), m.get("graph_scale", 1),
                  m["max_steps"], t, m.get("seed") if t else None))
    return keys


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--only", choices=list(PLAN))
    args = ap.parse_args(argv)
    phases = [args.only] if args.only else list(PLAN)
    todo, done = [], done_keys()
    for ph in phases:
        for j in jobs(ph):
            todo.append((ph, j, key_of(j) in done))
    for ph, j, is_done in todo:
        print(f"[{'done' if is_done else 'todo'}] {ph:<8} python -m harness.run_eval {' '.join(j)}")
    remaining = [(ph, j) for ph, j, d in todo if not d]
    print(f"\n{len(todo) - len(remaining)} done, {len(remaining)} to run.")
    if args.list or not remaining:
        return
    for i, (ph, j) in enumerate(remaining, 1):
        print(f"\n===== [{i}/{len(remaining)}] {ph}: {' '.join(j)} =====", flush=True)
        t0 = time.time()
        run_eval.main(j)
        print(f"===== finished in {(time.time() - t0) / 60:.1f} min =====")
    print("\nAll done. Next:  python -m harness.aggregate")


if __name__ == "__main__":
    main()
