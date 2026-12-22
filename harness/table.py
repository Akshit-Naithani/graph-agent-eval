"""Plain-ASCII and Markdown tables (ASCII so it prints cleanly in Windows cmd)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS_DIR = ROOT / "runs"
REPORTS_DIR = ROOT / "reports"


def _cells(headers, rows):
    return [list(map(str, headers))] + [[str(c) for c in r] for r in rows]


def ascii_table(headers, rows):
    cells = _cells(headers, rows)
    widths = [max(len(r[i]) for r in cells) for i in range(len(headers))]
    fmt = lambda r: "  ".join(c.ljust(w) for c, w in zip(r, widths))
    return "\n".join([fmt(cells[0]), "  ".join("-" * w for w in widths)] + [fmt(r) for r in cells[1:]])


def md_table(headers, rows):
    cells = _cells(headers, rows)
    out = ["| " + " | ".join(cells[0]) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(c.replace("|", "/") for c in r) + " |" for r in cells[1:]]
    return "\n".join(out)


def pct(x):
    return f"{100 * x:.1f}%"


def load_run(path):
    p = Path(path)
    if not p.exists() and (RUNS_DIR / p.name).exists():
        p = RUNS_DIR / p.name
    return json.loads(p.read_text(encoding="utf-8"))


def run_label(meta, seed=True):
    label = f"{meta['model']} / {meta['prompt_version']} / {meta['toolset']}"
    if meta.get("verify", "off") != "off":
        label += f" / verify-{meta['verify']}"
    if meta.get("graph_scale", 1) != 1:
        label += f" / {meta.get('graph_nodes')} nodes"
    if meta.get("json_mode"):
        label += " / json-mode"
    if meta.get("temperature"):
        label += f" / T={meta['temperature']:g}" + (f" seed {meta['seed']}" if seed else "")
    if meta.get("tag"):
        label += f" ({meta['tag']})"
    return label
