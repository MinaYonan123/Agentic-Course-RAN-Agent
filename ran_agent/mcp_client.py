"""Run the agent's evidence gathering through the MCP server (stdio)."""
import asyncio, json, sys
from mcp import ClientSession, StdioServerParameters, stdio_client
async def _call(cell, at):
    async with stdio_client(StdioServerParameters(command=sys.executable, args=["-m", "ran_agent.mcp_server"])) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            res = await s.call_tool("evidence_bundle", {"cell": cell, "at": at})
            return json.loads(res.content[0].text)
def evidence(cell, at): return asyncio.run(_call(cell, at))
