"""Finance tools the model can call. Thin wrappers around logic.py.

Toolsets:
  full  = lookups + tools that do the exact reasoning (subsidiaries, ownership maths,
          sanctions rule). The LLM plans; the symbolic tools compute.
  basic = lookups only. The LLM must do the multi-hop reasoning and arithmetic itself.
Comparing the two is the neuro-symbolic experiment.
"""
import difflib

from core.resolve import norm
from core.tools import BadArgs, EntityNotFound, Tool, ToolRegistry
from domains.finance import logic

RELATIONS = ["owners", "holdings", "lenders", "borrowers", "country"]
ENTITY = "exact entity name or id"


def build_tools(G, resolver, toolset="full"):
    blocked = logic.sanctioned_set(G)
    nm = resolver.name

    def node(entity):
        nid = resolver(entity)
        if nid is None:
            raise EntityNotFound(f"No entity called '{entity}'. Use find_entity to look up the exact name.")
        return nid

    def brief(nid):
        return {"name": nm(nid), "id": nid, "type": G.nodes[nid]["type"]}

    def find_entity(name):
        q = norm(name)
        if not q:
            raise BadArgs("name must not be empty")
        all_names = {norm(d["name"]): n for n, d in G.nodes(data=True)}
        hits = [n for k, n in all_names.items() if q in k]
        hits += [all_names[k] for k in difflib.get_close_matches(q, list(all_names), n=5, cutoff=0.6)]
        seen, out = set(), []
        for n in hits:
            if n not in seen:
                seen.add(n)
                out.append(brief(n))
        return {"matches": out[:5]} if out else {"matches": [], "note": "No matches. Try a shorter name."}

    def get_entity(entity):
        n = node(entity)
        d = G.nodes[n]
        info = brief(n)
        if d["type"] != "country":
            c = logic.country_of(G, n)
            info["country"] = nm(c) if c else None
            info["on_sanctions_list"] = bool(d.get("listed_sanctioned"))
        if "sector" in d:
            info["sector"] = d["sector"]
        return info

    def get_neighbors(entity, relation):
        n = node(entity)
        if relation not in RELATIONS:
            raise BadArgs(f"relation must be one of {RELATIONS}")
        if relation == "owners":
            items = [{**brief(u), "pct": p} for u, p in logic.owners(G, n)]
        elif relation == "holdings":
            items = [{**brief(v), "pct": p} for v, p in logic.holdings(G, n)]
        elif relation == "lenders":
            items = [{"name": nm(u), "id": u, "amount_m": a} for u, a in logic.lenders(G, n)]
        elif relation == "borrowers":
            items = [{"name": nm(v), "id": v, "amount_m": a} for v, a in logic.borrowers(G, n)]
        else:
            c = logic.country_of(G, n)
            items = [{"name": nm(c), "id": c}] if c else []
        return {"entity": nm(n), "relation": relation, "results": items}

    def subsidiaries(entity):
        n = node(entity)
        subs = logic.subsidiaries(G, n)
        return {"entity": nm(n), "subsidiaries": [
            {"name": nm(s), "id": s, "parent": nm(p), "parent_pct": pct}
            for s, (p, pct) in sorted(subs.items())]}

    def effective_ownership(owner, target):
        a, b = node(owner), node(target)
        chains = logic.ownership_chains(G, a, b, limit=10)
        lines = []
        for chain in chains:
            parts, prod = [], 1.0
            for x, pct in chain:
                parts.append(f"{nm(x)} -{pct}%->")
                prod *= pct / 100
            lines.append(" ".join(parts) + f" {nm(b)} = {round(prod * 100, 4)}%")
        return {"owner": nm(a), "target": nm(b),
                "effective_pct": logic.effective_ownership(G, a, b), "chains": lines}

    def sanctions_check(entity):
        n = node(entity)
        s = logic.sanctions_status(G, n, blocked)
        return {"entity": nm(n), "on_sanctions_list": s["listed"],
                "sanctioned_under_50pct_rule": s["sanctioned"],
                "pct_owned_by_sanctioned_owners": s["sanctioned_owner_pct"],
                "sanctioned_owners": [{"name": nm(u), "pct": p} for u, p in s["sanctioned_owners"]]}

    basic = [
        Tool("find_entity", "Search entities by name. Returns up to 5 matches with exact names, ids and types.",
             {"name": "full or partial name"}, find_entity),
        Tool("get_entity", "Details of one entity: type, country, sector, and whether it is "
             "directly on the sanctions list.", {"entity": ENTITY}, get_entity),
        Tool("get_neighbors", "Directly connected entities. owners = who owns shares in it (with %); "
             "holdings = what it owns shares in (with %); lenders = banks lending to it (GBP m); "
             "borrowers = companies a bank lends to; country = where it is incorporated.",
             {"entity": ENTITY, "relation": "one of: " + ", ".join(RELATIONS)}, get_neighbors),
    ]
    reasoning = [
        Tool("subsidiaries", "All subsidiaries of an entity: companies it owns more than 50% of, "
             "plus their subsidiaries, recursively.", {"entity": ENTITY}, subsidiaries),
        Tool("effective_ownership", "Total effective % of target held by owner, multiplying % along "
             "every ownership chain and adding the chains.",
             {"owner": ENTITY, "target": ENTITY}, effective_ownership),
        Tool("sanctions_check", "Sanctions status under the 50% rule: whether it is listed, whether it "
             "is sanctioned under the rule, and the % held by sanctioned owners.",
             {"entity": ENTITY}, sanctions_check),
    ]
    if toolset == "basic":
        return ToolRegistry(basic)
    if toolset == "full":
        return ToolRegistry(basic + reasoning)
    raise ValueError(f"Unknown toolset '{toolset}' (use 'full' or 'basic')")
