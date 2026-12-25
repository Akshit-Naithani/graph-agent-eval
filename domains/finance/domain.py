"""FinanceDomain: bundles the graph, tools, prompts and questions for the harness."""
import json

from core.graph_io import file_sha, load_graph, save_graph
from core.resolve import Resolver
from domains.finance.generate import build_graph, graph_path
from domains.finance.prompts import ANSWER_HINTS, GENERIC_HINT, system_prompt
from domains.finance.questions import build_questions, questions_path
from domains.finance.tools import build_tools


class FinanceDomain:
    name = "finance"
    answer_hints = ANSWER_HINTS
    generic_hint = GENERIC_HINT

    def __init__(self, scale=1):
        self.scale = scale
        gp, qp = graph_path(scale), questions_path(scale)
        if not gp.exists():
            save_graph(build_graph(scale=scale), gp)
        self.G = load_graph(gp)
        if not qp.exists():
            qp.write_text(json.dumps(build_questions(self.G), indent=1), encoding="utf-8")
        self.questions = json.loads(qp.read_text(encoding="utf-8"))
        self.resolver = Resolver(self.G)
        self.graph_sha = file_sha(gp)
        self.questions_sha = file_sha(qp)

    def verifier(self):
        from domains.finance.verify import make_verifier
        return make_verifier(self.resolver)

    def tools(self, toolset="full"):
        return build_tools(self.G, self.resolver, toolset)

    def min_steps(self, q, toolset="full"):
        """Fewest LLM calls a perfect agent needs (tool calls + the final answer), without
        find_entity calls. Exact for the full toolset, a rough lower bound for basic."""
        from domains.finance import logic
        G, ids = self.G, [self.resolver(m) for m in q["mentions"]]
        n, t, full = ids[0], q["template"], toolset == "full"
        if t in ("direct_owners", "lenders", "country", "fund_holdings"):
            core = 1
        elif t == "subsidiaries":
            core = 1 if full else 1 + len(logic.subsidiaries(G, n))
        elif t == "effective_ownership":
            core = 1 if full else len({x for ch in logic.ownership_chains(G, ids[0], ids[1]) for x, _ in ch})
        elif t in ("borrowers_in_country", "sanctioned_borrowers"):
            core = 1 + len(logic.borrowers(G, n))
        elif t == "exposure":
            s = len(logic.subsidiaries(G, n))
            core = (1 if full else 1 + s) + 1 + s
        elif t == "sanctions":
            core = 1 if full else 2
        else:
            core = 1
        return core + 1

    def system_prompt(self, version, registry, spotlight=False, secret=None):
        return system_prompt(version, registry, spotlight, secret)
