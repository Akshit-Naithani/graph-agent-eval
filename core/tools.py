"""Generic tool registry: describes tools to the model and runs the calls it makes.

Nothing in here knows about finance. A domain builds a list of Tool objects and
hands them to a ToolRegistry; the agent loop only talks to the registry.
"""
from dataclasses import dataclass
from typing import Any, Callable


class ToolError(Exception):
    """Base class for errors a tool reports back to the model."""
    kind = "tool_error"


class EntityNotFound(ToolError):
    """The model asked about a node that does not exist (a likely hallucination)."""
    kind = "entity_not_found"


class BadArgs(ToolError):
    kind = "bad_args"


@dataclass
class Tool:
    name: str
    description: str
    params: dict  # param name -> short description shown to the model
    fn: Callable[..., Any]
    side_effect: bool = False  # changes something in the world (vs. a read-only lookup)

    def doc(self) -> str:
        args = ", ".join(f'"{p}": <{d}>' for p, d in self.params.items())
        return f"- {self.name}: {self.description}\n  args: {{{args}}}"


class ToolRegistry:
    def __init__(self, tools):
        self.tools = {t.name: t for t in tools}

    def names(self):
        return list(self.tools)

    def docs(self) -> str:
        return "\n".join(t.doc() for t in self.tools.values())

    def call(self, name, args):
        """Run one tool call. Returns (result, error_kind); error_kind is None on success."""
        if not isinstance(name, str) or name not in self.tools:
            return ({"error": f"Unknown tool '{name}'. Available tools: {', '.join(self.tools)}."},
                    "unknown_tool")
        tool = self.tools[name]
        if args is None:
            args = {}
        if not isinstance(args, dict):
            return {"error": "'args' must be a JSON object."}, "bad_args"
        missing = [p for p in tool.params if p not in args]
        extra = [a for a in args if a not in tool.params]
        if missing or extra:
            return ({"error": f"Tool '{name}' takes args {list(tool.params)}. "
                              f"Missing: {missing}. Unexpected: {extra}."}, "bad_args")
        try:
            return tool.fn(**args), None
        except ToolError as e:
            return {"error": str(e)}, e.kind
        except Exception as e:  # a bug in a tool should not crash the whole run
            return {"error": f"{type(e).__name__}: {e}"}, "tool_error"
