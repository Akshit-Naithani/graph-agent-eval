"""Exact graph logic: the symbolic half of the system.

Both the agent's tools and the test-set answers are computed with these functions,
and tests/test_logic.py checks them by hand on a tiny graph, so the "correct answers"
do not depend on any model.

The sanctions rule is a simplified version of the real-world "50% rule": an entity
is sanctioned if it is on the list, or if sanctioned owners together directly own
50% or more of it. Status passes down chains, but percentages are NOT multiplied:
a sanctioned person owning 40% of a company that owns 100% of another sanctions neither.
"""
from functools import lru_cache


def _out(G, n, rel):
    return [(v, d) for _, v, d in G.out_edges(n, data=True) if d["rel"] == rel]


def _in(G, n, rel):
    return [(u, d) for u, _, d in G.in_edges(n, data=True) if d["rel"] == rel]


def owners(G, n):
    return sorted((u, d["pct"]) for u, d in _in(G, n, "owns"))


def holdings(G, n):
    return sorted((v, d["pct"]) for v, d in _out(G, n, "owns"))


def lenders(G, n):
    return sorted((u, d["amount_m"]) for u, d in _in(G, n, "lends_to"))


def borrowers(G, n):
    return sorted((v, d["amount_m"]) for v, d in _out(G, n, "lends_to"))


def country_of(G, n):
    c = _out(G, n, "based_in")
    return c[0][0] if c else None


def subsidiaries(G, n):
    """Companies owned >50% by n or by one of n's subsidiaries. Returns {sub: (parent, pct)}."""
    found, stack = {}, [n]
    while stack:
        x = stack.pop()
        for v, pct in holdings(G, x):
            if pct > 50 and v != n and v not in found:
                found[v] = (x, pct)
                stack.append(v)
    return found


def ownership_chains(G, a, b, limit=50):
    """Every ownership path from a to b, as lists of (node, pct_of_next) steps."""
    chains = []

    def walk(x, path):
        if len(chains) >= limit:
            return
        for v, pct in holdings(G, x):
            if v == b:
                chains.append(path + [(x, pct)])
            elif v not in {p for p, _ in path}:
                walk(v, path + [(x, pct)])

    walk(a, [])
    return chains


def effective_ownership(G, a, b):
    """Total % of b owned by a: multiply along each chain, add the chains."""

    @lru_cache(maxsize=None)
    def eff(x):
        total = 0.0
        for v, pct in holdings(G, x):
            total += pct / 100.0 * (1.0 if v == b else eff(v))
        return total

    return round(eff(a) * 100.0, 4)


def sanctioned_set(G):
    """All entities sanctioned under the 50% rule (fixed point over the ownership DAG)."""
    blocked = {n for n, d in G.nodes(data=True) if d.get("listed_sanctioned")}
    changed = True
    while changed:
        changed = False
        for n, d in G.nodes(data=True):
            if n in blocked or d["type"] not in ("company", "bank"):
                continue
            if sum(p for u, p in owners(G, n) if u in blocked) >= 50:
                blocked.add(n)
                changed = True
    return blocked


def sanctions_status(G, n, blocked=None):
    blocked = sanctioned_set(G) if blocked is None else blocked
    sanc_owners = [(u, p) for u, p in owners(G, n) if u in blocked]
    return {"listed": bool(G.nodes[n].get("listed_sanctioned")),
            "sanctioned": n in blocked,
            "sanctioned_owner_pct": sum(p for _, p in sanc_owners),
            "sanctioned_owners": sanc_owners}


def exposure(G, n):
    """Banks that lend to n or to any of its subsidiaries."""
    group = {n} | set(subsidiaries(G, n))
    return {b for c in group for b, _ in lenders(G, c)}
