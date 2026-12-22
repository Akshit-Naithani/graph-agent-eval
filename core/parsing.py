"""Turn a raw model reply into a JSON object, and record how clean the reply was.

strict    = the whole reply (after removing <think> blocks) is exactly one JSON object
recovered = a JSON object could be pulled out of it (e.g. from a ```json fence or
            surrounded by chatty text). Strict replies are also recovered.
"""
import json
import re
from dataclasses import dataclass

THINK_RE = re.compile(r"<think>.*?</think>", re.S)
FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.S)


@dataclass
class Parsed:
    obj: dict | None
    strict: bool
    recovered: bool


def clean(text: str) -> str:
    text = THINK_RE.sub("", text or "")
    if "<think>" in text:  # unclosed think block: keep whatever follows it, if anything
        text = text.split("<think>")[0]
    return text.strip()


def parse_reply(text: str) -> Parsed:
    t = clean(text)
    try:
        obj = json.loads(t)
        if isinstance(obj, dict):
            return Parsed(obj, True, True)
    except json.JSONDecodeError:
        pass

    m = FENCE_RE.search(t)
    candidate = m.group(1).strip() if m else t
    decoder = json.JSONDecoder()
    for i, ch in enumerate(candidate):
        if ch == "{":
            try:
                obj, _ = decoder.raw_decode(candidate[i:])
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                return Parsed(obj, False, True)
    return Parsed(None, False, False)
