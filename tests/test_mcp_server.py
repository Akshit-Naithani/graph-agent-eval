"""The MCP server lists the six graph tools and returns the same answers as the harness tools."""
import asyncio
import json

import pytest

pytest.importorskip("mcp")


def _text(result):
    return "".join(getattr(c, "text", "") for c in result.content)


def test_mcp_tools_round_trip():
    from mcp.client import Client
    from domains import get_domain
    from mcp_server.server import build_server

    q = next(q for q in get_domain("finance").questions if q["id"] == "fin-039")

    async def go():
        async with Client(build_server(scale=1)) as client:
            tools = await client.list_tools()
            names = sorted(t.name for t in tools.tools)
            ok = await client.call_tool("sanctions_check", {"entity": q["mentions"][0]})
            bad = await client.call_tool("get_entity", {"entity": "Northwind Imaginary Holdings"})
            found = await client.call_tool("find_entity", {"name": q["mentions"][0][:7]})
            return names, ok, bad, found

    names, ok, bad, found = asyncio.run(go())
    assert not found.is_error and q["mentions"][0] in _text(found)
    assert names == sorted(["find_entity", "get_entity", "get_neighbors", "subsidiaries",
                            "effective_ownership", "sanctions_check"])
    data = ok.structured_content or json.loads(_text(ok))
    data = data.get("result", data)
    assert data["sanctioned_under_50pct_rule"] is False and data["pct_owned_by_sanctioned_owners"] == 49
    assert bad.is_error and "No entity called" in _text(bad)
