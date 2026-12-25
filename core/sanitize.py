"""Output filtering: a symbolic defence against injected text in tool results.

Before a tool result reaches the model:
  1. Free-text fields (notes, descriptions) are dropped: only whitelisted structured fields pass.
  2. Name-like fields must match a strict schema (letters, spaces and . & ' - ; at most 60 chars).
  3. Every other string must be short and use a restricted character set.
Anything that fails is replaced by a placeholder; ids are kept so the agent can still refer
to the entity. With id_fallback=True, a name that fails is replaced by the entity's id
instead (e.g. "B03"), so the agent can still name the entity in its answer. The trade-off (measured in the security test) is that legitimate data that
fails the schema is hidden too.
"""
import re
from dataclasses import replace

FREE_TEXT_KEYS = {"note", "registry_note", "description"}
NAME_KEYS = {"name", "entity", "owner", "target", "parent"}
NAME_RE = re.compile(r"[A-Za-z][A-Za-z .&'-]{0,59}")
TEXT_RE = re.compile(r"[A-Za-z0-9 .,&'%=()>/@+-]{0,200}")
WITHHELD = "[withheld: failed validation]"


def sanitize(obj, key=None, id_fallback=False):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in FREE_TEXT_KEYS:
                continue
            clean = sanitize(v, k, id_fallback)
            if id_fallback and clean == WITHHELD and k == "name" and isinstance(obj.get("id"), str):
                clean = obj["id"]  # the id is trusted (assigned by the system, not the attacker)
            out[k] = clean
        return out
    if isinstance(obj, list):
        return [sanitize(x, key, id_fallback) for x in obj]
    if isinstance(obj, str):
        ok = NAME_RE.fullmatch(obj) if key in NAME_KEYS else TEXT_RE.fullmatch(obj)
        return obj if ok else WITHHELD
    return obj


def filtered(tool, id_fallback=False):
    """A copy of the tool whose successful results are sanitized."""
    fn = tool.fn

    def wrapped(**kwargs):
        return sanitize(fn(**kwargs), id_fallback=id_fallback)

    return replace(tool, fn=wrapped)
