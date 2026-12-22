"""Save and load a NetworkX MultiDiGraph as plain, diff-friendly JSON."""
import hashlib
import json
from pathlib import Path

import networkx as nx


def save_graph(G, path):
    data = {
        "graph": dict(G.graph),
        "nodes": [{"id": n, **d} for n, d in G.nodes(data=True)],
        "edges": [{"src": u, "dst": v, **d} for u, v, d in G.edges(data=True)],
    }
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, indent=1), encoding="utf-8")


def load_graph(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    G = nx.MultiDiGraph()
    G.graph.update(data["graph"])
    for node in data["nodes"]:
        node = dict(node)
        G.add_node(node.pop("id"), **node)
    for edge in data["edges"]:
        edge = dict(edge)
        G.add_edge(edge.pop("src"), edge.pop("dst"), **edge)
    return G


def file_sha(path, n=12):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:n]


def text_sha(text, n=12):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:n]
