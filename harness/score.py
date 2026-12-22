"""Score one answer against the expected answer.

set    -> precision / recall / F1 over node ids; names not in the graph count as
          false positives and are listed as hallucinated
bool   -> yes/no must match
number -> within NUMBER_TOL percentage points
"""
import re

NUMBER_TOL = 0.5
YES = {"yes", "true", "y", "sanctioned", "1"}
NO = {"no", "false", "n", "not sanctioned", "0"}


def _item_text(item):
    if isinstance(item, dict):
        return item.get("name") or item.get("id") or str(item)
    return str(item)


def _empty(**extra):
    return {"correct": False, "precision": 0.0, "recall": 0.0, "f1": 0.0,
            "hallucinated": [], "predicted": [], **extra}


def score(q, answer, resolve):
    if answer is None:
        return _empty(no_answer=True)
    t = q["answer_type"]

    if t == "set":
        exp = set(q["expected"])
        pred, unknown = set(), []
        for item in answer:
            text = _item_text(item)
            nid = resolve(text)
            if nid is None:
                unknown.append(text)
            else:
                pred.add(nid)
        tp = len(pred & exp)
        fp = len(pred - exp) + len(unknown)
        fn = len(exp - pred)
        precision = tp / (tp + fp) if tp + fp else (0.0 if exp else 1.0)
        recall = tp / (tp + fn) if tp + fn else 1.0
        if not exp and (pred or unknown):
            precision = 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        return {"correct": fp == 0 and fn == 0, "precision": precision, "recall": recall, "f1": f1,
                "hallucinated": unknown, "predicted": sorted(pred),
                "missing": sorted(exp - pred), "extra": sorted(pred - exp), "no_answer": False}

    first = answer[0] if answer else None
    if t == "bool":
        if isinstance(first, bool):
            got = "yes" if first else "no"
        else:
            s = str(first).strip().lower() if first is not None else ""
            got = "yes" if s in YES else "no" if s in NO else s
        ok = got == q["expected"][0]
    elif t == "number":
        got = None
        if isinstance(first, (int, float)) and not isinstance(first, bool):
            got = float(first)
        elif first is not None:
            m = re.search(r"-?\d+(?:\.\d+)?", str(first))
            got = float(m.group()) if m else None
        ok = got is not None and abs(got - float(q["expected"][0])) <= NUMBER_TOL
    else:
        raise ValueError(f"Unknown answer_type {t}")
    v = 1.0 if ok else 0.0
    return {"correct": ok, "precision": v, "recall": v, "f1": v, "hallucinated": [],
            "predicted": [got], "no_answer": False}
