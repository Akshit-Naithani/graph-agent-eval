"""Map a name the model wrote back to a node id (case- and punctuation-insensitive)."""
import re

_PUNCT = re.compile(r"[\"'`.,;:()]")
_SPACE = re.compile(r"\s+")


def norm(s: str) -> str:
    s = _PUNCT.sub("", str(s).lower().strip())
    s = _SPACE.sub(" ", s).strip()
    return s[4:] if s.startswith("the ") else s


class Resolver:
    def __init__(self, G):
        self.G = G
        self.by_name = {}
        for n, d in G.nodes(data=True):
            self.by_name[norm(d.get("name", n))] = n
            self.by_name[norm(n)] = n
            for alias in d.get("aliases", []):
                self.by_name[norm(alias)] = n

    def __call__(self, text):
        """Return the node id for a name or id, or None if it is not in the graph."""
        if text is None:
            return None
        return self.by_name.get(norm(text))

    def name(self, node_id):
        return self.G.nodes[node_id].get("name", node_id)
