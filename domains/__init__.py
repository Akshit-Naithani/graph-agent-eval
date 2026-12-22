"""Domain registry. Each domain supplies a graph, tools, prompts and questions.
The agent loop and the harness are shared across domains."""


def get_domain(name, scale=1):
    if name == "finance":
        from domains.finance.domain import FinanceDomain
        return FinanceDomain(scale=scale)
    raise ValueError(f"Unknown domain '{name}'. Available: finance (software comes next)")
