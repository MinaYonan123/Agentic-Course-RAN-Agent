"""Scores diagnosis only. Detection is out of scope: the harness supplies cell and time."""
import json, sys, datetime as dt
from .data import D
from .graph import app
split = sys.argv[1] if len(sys.argv) > 1 else "dev"
rows = [r for r in map(json.loads, open(D / "ground_truth.jsonl")) if r["split"] == split]
hit = abstain = 0
for r in rows:
    at = (dt.datetime.fromisoformat(r["start"]) + dt.timedelta(minutes=45)).isoformat()
    cause = app.invoke({"cell": r["cells"][0], "at": at})["cause"]
    hit += cause == r["fault"]
    abstain += cause == "abstain"
print(f"split={split} n={len(rows)} correct={hit} ({hit/len(rows):.0%}) abstain={abstain}")
