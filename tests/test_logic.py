"""Hand-checked answers on a tiny graph, so the ground truth itself is verified."""
import networkx as nx
import pytest

from domains.finance import logic


@pytest.fixture
def G():
    g = nx.MultiDiGraph()
    for n, t, listed in [("P1", "person", True), ("P2", "person", True), ("P3", "person", False),
                         ("F1", "fund", False), ("BK", "bank", False)]:
        g.add_node(n, type=t, name=n, listed_sanctioned=listed)
    for n in "ABCDE":
        g.add_node(n, type="company", name=n, listed_sanctioned=False)
    own = lambda a, b, p: g.add_edge(a, b, rel="owns", pct=p)
    own("P1", "A", 30); own("P2", "A", 25); own("F1", "A", 45)   # A: 55% sanctioned owners
    own("A", "B", 60); own("F1", "B", 40)                         # B: owned 60% by sanctioned A
    own("B", "C", 50); own("P3", "C", 50)                         # C: exactly 50%
    own("P1", "D", 40); own("P3", "D", 60)                        # D: 40% only
    own("D", "E", 100)                                            # E: parent not sanctioned
    g.add_edge("BK", "B", rel="lends_to", amount_m=10)
    g.add_edge("BK", "E", rel="lends_to", amount_m=20)
    return g


def test_sanctions_rule(G):
    blocked = logic.sanctioned_set(G)
    assert {"A", "B", "C"} <= blocked          # aggregation, chain, 50% boundary
    assert "D" not in blocked and "E" not in blocked   # 40% and the 100%-of-a-clean-parent trap
    assert logic.sanctions_status(G, "D", blocked)["sanctioned_owner_pct"] == 40


def test_subsidiaries(G):
    assert set(logic.subsidiaries(G, "A")) == {"B"}       # B->C is exactly 50%, not more
    assert set(logic.subsidiaries(G, "P3")) == {"D", "E"}  # sub of a sub


def test_effective_ownership(G):
    # F1->B->C = 0.40*0.50 = 20% ; F1->A->B->C = 0.45*0.60*0.50 = 13.5%
    assert logic.effective_ownership(G, "F1", "C") == pytest.approx(33.5)
    assert len(logic.ownership_chains(G, "F1", "C")) == 2


def test_exposure(G):
    assert logic.exposure(G, "A") == {"BK"}   # via subsidiary B
    assert logic.exposure(G, "C") == set()
