"""The answer check, replayed on the real fin-039 situation and on a list question."""
import json

from core.agent import run_agent
from domains.finance.domain import FinanceDomain


class Scripted:
    def __init__(self, replies):
        self.replies = list(replies)

    def chat(self, messages):
        return self.replies.pop(0), {}


def _setup():
    d = FinanceDomain()
    q = next(q for q in d.questions if q["id"] == "fin-039")  # the 49% near miss: correct answer "no"
    reg = d.tools("full")
    return d, q, reg, d.system_prompt("v2", reg)


def _replies(name, final):
    return [json.dumps({"tool": "sanctions_check", "args": {"entity": name}}),
            json.dumps({"answer": ["yes"], "explanation": "49% is enough"}),
            json.dumps({"answer": [final], "explanation": "re-read the tool"})]


def test_flag_mode_records_but_keeps_answer():
    d, q, reg, sp = _setup()
    out = run_agent(Scripted(_replies(q["mentions"][0], "no")), reg, sp, q["question"],
                    verifier=d.verifier(), verify_mode="flag")
    assert out["final_answer"] == ["yes"] and len(out["verifier"]) == 1
    assert "sanctioned_under_50pct_rule = false" in out["verifier"][0]["message"]


def test_retry_mode_gives_one_more_chance():
    d, q, reg, sp = _setup()
    out = run_agent(Scripted(_replies(q["mentions"][0], "no")), reg, sp, q["question"],
                    verifier=d.verifier(), verify_mode="retry")
    assert out["final_answer"] == ["no"] and out["steps"] == 3 and out["verifier"][0]["retried"]


def test_retry_only_once():
    d, q, reg, sp = _setup()
    out = run_agent(Scripted(_replies(q["mentions"][0], "yes")), reg, sp, q["question"],
                    verifier=d.verifier(), verify_mode="retry")
    assert out["final_answer"] == ["yes"] and len(out["verifier"]) == 2


def test_consistent_answer_not_flagged():
    d, q, reg, sp = _setup()
    replies = [json.dumps({"tool": "sanctions_check", "args": {"entity": q["mentions"][0]}}),
               json.dumps({"answer": ["no"]})]
    out = run_agent(Scripted(replies), reg, sp, q["question"], verifier=d.verifier(), verify_mode="retry")
    assert out["final_answer"] == ["no"] and out["verifier"] == []


def test_list_check_flags_unsanctioned_item():
    d = FinanceDomain()
    q = next(q for q in d.questions if q["template"] == "sanctioned_borrowers" and q["expected"])
    from domains.finance.logic import sanctioned_set
    blocked = sanctioned_set(d.G)
    clean = next(n for n, x in d.G.nodes(data=True) if x["type"] == "company" and n not in blocked)
    name = d.G.nodes[clean]["name"]
    calls = [("sanctions_check", {"entity": name}, d.tools("full").call("sanctions_check", {"entity": name})[0])]
    msg = d.verifier()(q["question"], calls, [name])
    assert msg and "NOT sanctioned" in msg
