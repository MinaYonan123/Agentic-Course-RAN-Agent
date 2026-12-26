"""Accuracy per fault as fault signatures get weaker (1.0 = as generated)."""
import json, datetime as dt
from .data import D
from .diagnose import evidence, diagnose
def run(profile="rules", split="test"):
    rows = [r for r in map(json.loads, open(D / "ground_truth.jsonl")) if r["split"] == split]
    out = {}
    for r in rows:
        at = (dt.datetime.fromisoformat(r["start"]) + dt.timedelta(minutes=45)).isoformat()
        e = evidence(r["cells"][0], at)
        for s in (1.0, .6, .3):
            k = e["kpi_ratio"]
            weak = {**e, "kpi_ratio": k and {n: 1 + (v - 1) * s for n, v in k.items()}}
            try: ok = diagnose(weak, profile) == r["fault"]
            except Exception: ok = False
            t = out.setdefault(r["fault"], {}).setdefault(str(s), [0, 0]); t[0] += ok; t[1] += 1
    return out
if __name__ == "__main__": print(json.dumps(run(), indent=1))
