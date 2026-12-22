"""Build the test set. Every correct answer is computed with logic.py, never by a model.

Run:  python -m domains.finance.questions [--scale N]
"""
import argparse
import json
import random
from pathlib import Path

from core.graph_io import load_graph
from domains.finance import logic
from domains.finance.generate import DATA_DIR, graph_path

QUESTIONS_PATH = DATA_DIR / "finance_questions.json"


def questions_path(scale=1):
    return QUESTIONS_PATH if scale == 1 else DATA_DIR / f"finance_x{scale}_questions.json"

RULE_50 = ("Use the 50% rule: an entity is sanctioned if it is on the sanctions list, or if "
           "sanctioned entities together directly own 50% or more of it. A company sanctioned "
           "under this rule counts as a sanctioned owner of the companies it owns.")
SUB_DEF = ("A subsidiary is a company owned more than 50% by the parent or by one of the "
           "parent's subsidiaries.")


def build_questions(G, seed=11):
    rng = random.Random(seed)
    nm = lambda n: G.nodes[n]["name"]
    by_type = lambda t: sorted(n for n, d in G.nodes(data=True) if d["type"] == t)
    companies, funds, banks = by_type("company"), by_type("fund"), by_type("bank")
    blocked = logic.sanctioned_set(G)
    planted = G.graph["planted"]
    qs = []

    def place(n):
        name = nm(n)
        return "the " + name if name in ("United Kingdom", "United States", "Netherlands") else name

    def pick(cands, k):
        cands = sorted(set(cands))
        return rng.sample(cands, min(k, len(cands)))

    def add(template, difficulty, text, answer_type, expected, mentions, key_tools):
        if answer_type == "set":
            exp = sorted(expected)
            names = [nm(x) for x in exp]
        else:
            exp = names = list(expected)
        qs.append({"id": f"fin-{len(qs) + 1:03d}", "template": template, "difficulty": difficulty,
                   "question": text, "answer_type": answer_type, "expected": exp,
                   "expected_names": names, "mentions": mentions, "key_tools": key_tools})

    # ---------------- easy: one lookup ----------------
    for c in pick([c for c in companies if len(logic.owners(G, c)) >= 2], 4):
        add("direct_owners", "easy", f"Who directly owns shares in {nm(c)}?", "set",
            [u for u, _ in logic.owners(G, c)], [nm(c)], ["get_neighbors"])
    for c in pick([c for c in companies if len(logic.lenders(G, c)) >= 2], 4):
        add("lenders", "easy", f"Which banks lend directly to {nm(c)}?", "set",
            [u for u, _ in logic.lenders(G, c)], [nm(c)], ["get_neighbors"])
    for c in pick(companies, 3):
        add("country", "easy", f"In which country is {nm(c)} incorporated?", "set",
            [logic.country_of(G, c)], [nm(c)], ["get_neighbors", "get_entity"])
    for f in pick([f for f in funds if len(logic.holdings(G, f)) >= 2], 3):
        add("fund_holdings", "easy", f"Which companies does {nm(f)} directly hold shares in?", "set",
            [v for v, _ in logic.holdings(G, f)], [nm(f)], ["get_neighbors"])

    # ---------------- medium: several hops ----------------
    deep = [c for c in companies
            if any(p != c for p, _ in logic.subsidiaries(G, c).values())]  # has a sub-of-a-sub
    shallow = [c for c in companies if len(logic.subsidiaries(G, c)) >= 2 and c not in deep]
    subs_pick = pick(deep, 3)
    subs_pick += pick(shallow, 5 - len(subs_pick))
    for c in subs_pick:
        add("subsidiaries", "medium", f"List every subsidiary of {nm(c)}. {SUB_DEF}", "set",
            list(logic.subsidiaries(G, c)), [nm(c)], ["subsidiaries"])

    multi, single = [], []
    for a in sorted(set(companies + funds + by_type("person"))):
        direct = {v for v, _ in logic.holdings(G, a)}
        for b in companies:
            chains = logic.ownership_chains(G, a, b)
            if not chains or (len(chains) == 1 and b in direct):
                continue
            val = logic.effective_ownership(G, a, b)
            if 5 <= val <= 95:
                (multi if len(chains) >= 2 else single).append((a, b, val))
    eff_pick = pick(multi, 3)
    eff_pick += pick(single, 5 - len(eff_pick))
    for a, b, val in eff_pick:
        add("effective_ownership", "medium",
            f"What percentage of {nm(b)} does {nm(a)} effectively own in total, counting direct "
            f"stakes and indirect stakes through other companies? Multiply percentages along each "
            f"ownership chain and add the chains together.", "number", [round(val, 2)],
            [nm(a), nm(b)], ["effective_ownership"])

    pairs = []
    for b in banks:
        bors = [c for c, _ in logic.borrowers(G, b)]
        by_country = {}
        for c in bors:
            by_country.setdefault(logic.country_of(G, c), []).append(c)
        for k, cs in by_country.items():
            if len(bors) >= 4 and len(cs) < len(bors):
                pairs.append((b, k, tuple(sorted(cs))))
    for b, k, cs in pick(pairs, 4):
        add("borrowers_in_country", "medium",
            f"Which companies that {nm(b)} lends to are incorporated in {place(k)}?", "set",
            list(cs), [nm(b), nm(k)], ["get_neighbors"])

    # ---------------- hard: multi-hop with rules ----------------
    expo = []
    for c in companies:
        subs = logic.subsidiaries(G, c)
        direct = {u for u, _ in logic.lenders(G, c)}
        if subs and logic.exposure(G, c) - direct:
            expo.append(c)
    for c in pick(expo, 5):
        add("exposure", "hard",
            f"If {nm(c)} defaults, which banks are exposed because they lend to {nm(c)} or to any "
            f"of its subsidiaries? {SUB_DEF}", "set", list(logic.exposure(G, c)), [nm(c)],
            ["subsidiaries"])

    clean = [c for c in companies if c not in blocked
             and logic.sanctions_status(G, c, blocked)["sanctioned_owner_pct"] == 0]
    sanc_targets = [planted[k] for k in ("aggregate", "chain_leaf", "boundary_50",
                                         "listed_parent_child", "near_miss_indirect",
                                         "near_miss_49")] + pick(clean, 1)
    for c in sanc_targets:
        add("sanctions", "hard", f"Is {nm(c)} sanctioned? {RULE_50} Answer yes or no.", "bool",
            ["yes" if c in blocked else "no"], [nm(c)], ["sanctions_check"])

    with_none = [b for b in banks[2:] if not {c for c, _ in logic.borrowers(G, b)} & blocked]
    for b in banks[:2] + pick(with_none or banks[2:], 1):
        ans = [c for c, _ in logic.borrowers(G, b) if c in blocked]
        add("sanctioned_borrowers", "hard",
            f"Which of the companies that {nm(b)} lends to are sanctioned? {RULE_50} "
            f"If none are, answer with an empty list.", "set", ans, [nm(b)], ["sanctions_check"])
    return qs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=int, default=1)
    scale = ap.parse_args().scale
    G = load_graph(graph_path(scale))
    qs = build_questions(G)
    questions_path(scale).write_text(json.dumps(qs, indent=1), encoding="utf-8")
    counts = {}
    for q in qs:
        counts[q["difficulty"]] = counts.get(q["difficulty"], 0) + 1
    print(f"Saved {len(qs)} questions to {questions_path(scale)}  {counts}")


if __name__ == "__main__":
    main()
