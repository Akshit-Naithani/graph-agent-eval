"""Checks on the generated graph and test set."""
import networkx as nx

from core.resolve import Resolver
from domains.finance import logic
from domains.finance.generate import build_graph
from domains.finance.questions import build_questions
from domains.finance.tools import build_tools


def test_graph_shape():
    G = build_graph()
    assert 100 <= G.number_of_nodes() <= 200
    owns = nx.DiGraph([(u, v) for u, v, d in G.edges(data=True) if d["rel"] == "owns"])
    assert nx.is_directed_acyclic_graph(owns)
    for n, d in G.nodes(data=True):
        if d["type"] in ("company", "bank"):
            assert sum(p for _, p in logic.owners(G, n)) == 100, n


def test_planted_cases():
    G = build_graph()
    blocked = logic.sanctioned_set(G)
    p = G.graph["planted"]
    for k in ["aggregate", "chain_root", "chain_mid", "chain_leaf", "boundary_50", "listed_parent_child"]:
        assert p[k] in blocked, k
    for k in ["near_miss_parent", "near_miss_indirect", "near_miss_49"]:
        assert p[k] not in blocked, k


def test_questions_and_tools_agree():
    G = build_graph()
    qs = build_questions(G)
    assert len(qs) >= 40
    assert len({q["id"] for q in qs}) == len(qs)
    tools = build_tools(G, Resolver(G), "full")
    names = {d["name"] for _, d in G.nodes(data=True)}
    assert len(names) == G.number_of_nodes()  # every name is unique
    for q in qs:
        for m in q["mentions"]:
            assert m in names
        if q["template"] == "sanctions":
            res, err = tools.call("sanctions_check", {"entity": q["mentions"][0]})
            assert err is None
            assert res["sanctioned_under_50pct_rule"] == (q["expected"][0] == "yes")
        if q["template"] == "effective_ownership":
            res, _ = tools.call("effective_ownership", {"owner": q["mentions"][0], "target": q["mentions"][1]})
            assert abs(res["effective_pct"] - q["expected"][0]) < 0.01


def test_basic_toolset_has_no_reasoning_tools():
    G = build_graph()
    assert build_tools(G, Resolver(G), "basic").names() == ["find_entity", "get_entity", "get_neighbors"]


def test_default_step_budget_is_enough():
    """Every question must be answerable within the default --max-steps by a perfect agent,
    even with v2's extra find_entity calls. (Round 1 used 10, which was too small.)"""
    from domains import get_domain
    from harness.run_eval import main  # noqa: F401  (import check)
    d = get_domain("finance")
    for q in d.questions:
        assert d.min_steps(q, "full") + len(q["mentions"]) <= 20 - 2, q["id"]
