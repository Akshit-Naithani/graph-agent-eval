"""Aggregate per-question results into run-level metrics."""
import math

DIFFICULTIES = ["easy", "medium", "hard"]


def _mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0


def _p95(xs):
    xs = sorted(xs)
    return xs[max(0, math.ceil(0.95 * len(xs)) - 1)] if xs else 0.0


def _group(rows):
    return {"n": len(rows),
            "accuracy": _mean(r["score"]["correct"] for r in rows),
            "mean_f1": _mean(r["score"]["f1"] for r in rows)}


def summarize(rows):
    agents = [r["agent"] for r in rows]
    replies = sum(a["replies"] for a in agents)
    s = {
        "n": len(rows),
        "accuracy": _mean(r["score"]["correct"] for r in rows),
        "mean_f1": _mean(r["score"]["f1"] for r in rows),
        "mean_precision": _mean(r["score"]["precision"] for r in rows),
        "mean_recall": _mean(r["score"]["recall"] for r in rows),
        "strict_json_rate": sum(a["strict_json"] for a in agents) / replies if replies else 0.0,
        "recovered_json_rate": sum(a["recovered_json"] for a in agents) / replies if replies else 0.0,
        "answered_rate": _mean(a["final_answer"] is not None for a in agents),
        "mean_steps": _mean(a["steps"] for a in agents),
        "step_limit_hits": sum(a["hit_step_limit"] for a in agents),
        "invalid_tool_calls": sum(a["tool_errors"]["unknown_tool"] + a["tool_errors"]["bad_args"]
                                  for a in agents),
        "entity_not_found": sum(a["tool_errors"]["entity_not_found"] for a in agents),
        "hallucinated_answer_items": sum(len(r["score"]["hallucinated"]) for r in rows),
        "repeated_calls": sum(a["repeated_calls"] for a in agents),
        "verifier_flags": sum(len(a.get("verifier", [])) for a in agents),
        "verifier_retries": sum(sum(v["retried"] for v in a.get("verifier", [])) for a in agents),
        "errors": sum(1 for a in agents if a["error"]),
        "mean_latency_s": _mean(a["latency_s"] for a in agents),
        "p95_latency_s": _p95([a["latency_s"] for a in agents]),
        "total_completion_tokens": sum(a["completion_tokens"] for a in agents),
    }
    s["by_difficulty"] = {d: _group([r for r in rows if r["difficulty"] == d])
                          for d in DIFFICULTIES if any(r["difficulty"] == d for r in rows)}
    templates = sorted({r["template"] for r in rows})
    s["by_template"] = {t: _group([r for r in rows if r["template"] == t]) for t in templates}
    return s
