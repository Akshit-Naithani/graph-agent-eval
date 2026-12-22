"""HTTP API for the agent: ask a question, get the answer and the full trace.

Run:   uvicorn api.app:app --port 8000      then open http://localhost:8000/docs
Needs Ollama running locally (or use model "mock-oracle" with a test question_id).

POST /ask   {"question": "Is Corford Holdings sanctioned? ..."}
            {"question_id": "fin-039", "verify": "retry"}   <- a test question, scored
GET  /health, /tools, /questions
"""
import os
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from core.agent import run_agent
from core.llm import OllamaError, make_llm
from domains import get_domain
from harness.score import score

GRAPH_SCALE = int(os.environ.get("KG_GRAPH_SCALE", "1"))
OLLAMA_HOST = os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434")

app = FastAPI(title="kg-agent-eval", version="1.0",
              description="Tool-using LLM agent over a synthetic financial knowledge graph. "
                          "Every answer comes with the tool-call trace.")
_dom = get_domain("finance", scale=GRAPH_SCALE)
_llms = {}


class AskRequest(BaseModel):
    question: str | None = Field(None, description="Free-text question about the graph")
    question_id: str | None = Field(None, description="Or a test-set id such as fin-039; the answer is scored")
    model: str = "qwen3:8b"
    prompt: Literal["v1", "v2"] = "v2"
    toolset: Literal["full", "basic"] = "full"
    verify: Literal["off", "flag", "retry"] = "retry"
    max_steps: int = Field(20, ge=1, le=40)
    no_think: bool = True


class ToolStep(BaseModel):
    step: int
    tool: str | None
    args: dict | None
    error: str | None
    result_preview: str


class AskResponse(BaseModel):
    answer: list | None
    explanation: str | None
    steps: int
    hit_step_limit: bool
    latency_s: float
    trace: list[ToolStep]
    answer_check: list[dict]
    expected: list | None = None
    correct: bool | None = None


def _llm(model, no_think):
    key = (model, no_think)
    if key not in _llms:
        llm = make_llm(model, host=OLLAMA_HOST, think=False if no_think else None)
        try:
            llm.preflight()
        except OllamaError as e:
            raise HTTPException(503, str(e))
        _llms[key] = llm
    return _llms[key]


@app.get("/health")
def health():
    return {"status": "ok", "graph_nodes": _dom.G.number_of_nodes(), "questions": len(_dom.questions)}


@app.get("/tools")
def tools(toolset: Literal["full", "basic"] = "full"):
    reg = _dom.tools(toolset)
    return [{"name": t.name, "description": t.description, "params": t.params} for t in reg.tools.values()]


@app.get("/questions")
def questions():
    return [{"id": q["id"], "difficulty": q["difficulty"], "template": q["template"],
             "question": q["question"]} for q in _dom.questions]


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    q = None
    if req.question_id:
        q = next((x for x in _dom.questions if x["id"] == req.question_id), None)
        if q is None:
            raise HTTPException(404, f"Unknown question_id {req.question_id}")
        text, hint = q["question"], _dom.answer_hints[q["answer_type"]]
    elif req.question:
        text, hint = req.question, _dom.generic_hint
    else:
        raise HTTPException(422, "Give either question or question_id")
    if req.model.startswith("mock-") and q is None:
        raise HTTPException(422, "Mock models only work with a question_id")

    llm = _llm(req.model, req.no_think)
    if hasattr(llm, "set_question"):
        llm.set_question(q)
    reg = _dom.tools(req.toolset)
    out = run_agent(llm, reg, _dom.system_prompt(req.prompt, reg), f"Question: {text}\n\n{hint}",
                    max_steps=req.max_steps, verifier=_dom.verifier(), verify_mode=req.verify)
    resp = AskResponse(
        answer=out["final_answer"], explanation=out["explanation"], steps=out["steps"],
        hit_step_limit=out["hit_step_limit"], latency_s=round(out["latency_s"], 2),
        trace=[ToolStep(step=c["step"], tool=c["tool"], args=c["args"] if isinstance(c["args"], dict) else None,
                        error=c["error_kind"], result_preview=c["result_preview"]) for c in out["tool_calls"]],
        answer_check=out["verifier"])
    if q is not None:
        s = score(q, out["final_answer"], _dom.resolver)
        resp.expected, resp.correct = q["expected_names"], s["correct"]
    return resp
