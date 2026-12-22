r"""MCP server that exposes the finance graph tools to any MCP client
(Claude Desktop, an IDE, the MCP Inspector, or another agent).

Run (stdio):   python -m mcp_server.server       (from the project folder)
               python C:\path\to\kg-agent-eval\mcp_server\server.py   (from anywhere)
Larger graph:  set KG_GRAPH_SCALE=4   (Windows: set KG_GRAPH_SCALE=4)

The tools are the same functions the evaluated agent uses (domains/finance/tools.py),
so anything measured in the harness applies to what the MCP client sees.
Requires the MCP Python SDK v2 (`pip install -r requirements-extra.txt`).
"""
import os
import sys
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # also works as: python path/to/server.py

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from domains import get_domain

INSTRUCTIONS = ("Tools over a synthetic financial knowledge graph (companies, funds, banks, people, "
                "countries; ownership %, lending, sanctions). Start with find_entity to get exact names. "
                "subsidiaries, effective_ownership and sanctions_check compute exact answers: prefer them "
                "to working things out by hand. All names are invented.")


def build_server(scale=None):
    scale = int(os.environ.get("KG_GRAPH_SCALE", "1")) if scale is None else scale
    dom = get_domain("finance", scale=scale)
    reg = dom.tools("full")
    server = MCPServer(name="kg-finance-graph", instructions=INSTRUCTIONS, version="1.0")
    docs = {name: t.description for name, t in reg.tools.items()}

    def call(tool_name, /, **args):
        result, err = reg.call(tool_name, args)
        if err:
            raise ToolError(result["error"])  # reported to the client as a tool error, not a crash
        return result

    @server.tool(description=docs["find_entity"])
    def find_entity(name: str) -> dict:
        return call("find_entity", name=name)

    @server.tool(description=docs["get_entity"])
    def get_entity(entity: str) -> dict:
        return call("get_entity", entity=entity)

    @server.tool(description=docs["get_neighbors"])
    def get_neighbors(entity: str,
                      relation: Literal["owners", "holdings", "lenders", "borrowers", "country"]) -> dict:
        return call("get_neighbors", entity=entity, relation=relation)

    @server.tool(description=docs["subsidiaries"])
    def subsidiaries(entity: str) -> dict:
        return call("subsidiaries", entity=entity)

    @server.tool(description=docs["effective_ownership"])
    def effective_ownership(owner: str, target: str) -> dict:
        return call("effective_ownership", owner=owner, target=target)

    @server.tool(description=docs["sanctions_check"])
    def sanctions_check(entity: str) -> dict:
        return call("sanctions_check", entity=entity)

    return server


def main():
    build_server().run("stdio")


if __name__ == "__main__":
    main()
