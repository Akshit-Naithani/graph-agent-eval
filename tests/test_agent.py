import json

from core.agent import run_agent
from core.parsing import parse_reply
from core.tools import EntityNotFound, Tool, ToolRegistry


class Scripted:
    def __init__(self, replies):
        self.replies = list(replies)

    def chat(self, messages):
        return self.replies.pop(0), {}


def _registry():
    def lookup(name):
        if name != "Acme":
            raise EntityNotFound(f"No entity called '{name}'")
        return {"name": "Acme"}
    return ToolRegistry([Tool("lookup", "find", {"name": "a name"}, lookup)])


def test_parse_variants():
    assert parse_reply('{"a": 1}').strict
    p = parse_reply('Sure!\n```json\n{"a": 1}\n```')
    assert p.recovered and not p.strict and p.obj == {"a": 1}
    assert parse_reply('<think>hmm {"x":1}</think>{"a": 2}').obj == {"a": 2}
    assert parse_reply("no json here").obj is None


def test_loop_tool_then_answer():
    llm = Scripted(["I will look it up",
                    json.dumps({"tool": "lookup", "args": {"name": "Ghost"}}),
                    json.dumps({"tool": "lookup", "args": {"name": "Acme"}}),
                    json.dumps({"answer": ["Acme"], "explanation": "found"})])
    out = run_agent(llm, _registry(), "sys", "q", max_steps=10)
    assert out["final_answer"] == ["Acme"]
    assert out["steps"] == 4 and out["unparseable"] == 1
    assert out["tool_errors"]["entity_not_found"] == 1
    assert not out["hit_step_limit"]


def test_step_limit_and_repeats():
    call = json.dumps({"tool": "lookup", "args": {"name": "Acme"}})
    out = run_agent(Scripted([call] * 5), _registry(), "sys", "q", max_steps=5)
    assert out["hit_step_limit"] and out["final_answer"] is None
    assert out["repeated_calls"] == 4


def test_bad_args_and_unknown_tool():
    llm = Scripted([json.dumps({"tool": "nope", "args": {}}),
                    json.dumps({"tool": "lookup", "args": {"nam": "Acme"}}),
                    json.dumps({"answer": []})])
    out = run_agent(llm, _registry(), "sys", "q")
    assert out["tool_errors"]["unknown_tool"] == 1 and out["tool_errors"]["bad_args"] == 1
    assert out["final_answer"] == []
