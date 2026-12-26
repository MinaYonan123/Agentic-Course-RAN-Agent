import os, sys
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from .diagnose import evidence, diagnose, rules
from .drills import supported
class State(TypedDict, total=False):
    cell: str
    at: str
    evidence: dict
    cause: str
    ticket: dict
def gather(s):
    if os.getenv("USE_MCP"):
        from .mcp_client import evidence as remote
        return {"evidence": remote(s["cell"], s["at"])}
    return {"evidence": evidence(s["cell"], s["at"])}
def decide(s):
    try:
        return {"cause": diagnose(s["evidence"])}
    except Exception:  # model down or misconfigured
        return {"cause": rules(s["evidence"])}
def verify(s):
    """Reject claims that the evidence cannot support."""
    return {"cause": s["cause"] if supported(s["evidence"], s["cause"]) else "abstain"}
def ticket(s):
    return {"ticket": {"cell": s["cell"], "time": s["at"], "probable_cause": s["cause"],
            "evidence": s["evidence"], "action": "recommend only; NOC review required"}}
g = StateGraph(State)
for n, f in [("gather", gather), ("decide", decide), ("verify", verify), ("ticket", ticket)]:
    g.add_node(n, f)
for a, b in [(START, "gather"), ("gather", "decide"), ("decide", "verify"), ("verify", "ticket"), ("ticket", END)]:
    g.add_edge(a, b)
app = g.compile()
def run(cell, at):
    """Traced when Langfuse keys are set; checkpointed when DATABASE_URL is set."""
    cfg = {"configurable": {"thread_id": f"{cell}@{at}"}}
    if os.getenv("LANGFUSE_PUBLIC_KEY"):
        from langfuse.langchain import CallbackHandler
        cfg["callbacks"] = [CallbackHandler()]
    inp = {"cell": cell, "at": at}
    if not os.getenv("DATABASE_URL"):
        return app.invoke(inp, cfg)
    from langgraph.checkpoint.postgres import PostgresSaver
    with PostgresSaver.from_conn_string(os.environ["DATABASE_URL"]) as saver:
        saver.setup()
        return g.compile(checkpointer=saver).invoke(inp, cfg)
if __name__ == "__main__":
    import json
    print(json.dumps(run(sys.argv[1], sys.argv[2])["ticket"], indent=2))
