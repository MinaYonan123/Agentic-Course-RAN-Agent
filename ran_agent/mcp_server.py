"""Read-only MCP tools over stdio."""
from mcp.server import MCPServer
from . import data
from .diagnose import evidence
mcp = MCPServer("ran-readonly")
@mcp.tool()
def kpi_ratios(cell: str, at: str) -> dict:
    """KPI values relative to the same time of day."""
    r = data.kpi_ratios(cell, at)
    return {"ok": r is not None, "ratios": r, "error": None if r else "missing sample"}
@mcp.tool()
def alarms(cell: str, at: str) -> list:
    """Alarms in the two hours before `at`."""
    return data.recent("alarms.csv", cell, at)
@mcp.tool()
def neighbours(cell: str) -> list:
    """Cells behind the same aggregation router."""
    return data.neighbours(cell)
@mcp.tool()
def evidence_bundle(cell: str, at: str) -> dict:
    """Reduced evidence for one cell."""
    return evidence(cell, at)
if __name__ == "__main__":
    mcp.run()
