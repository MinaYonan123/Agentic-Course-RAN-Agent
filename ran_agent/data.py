"""Read-only access to the synthetic data. Never reads ground_truth.jsonl."""
import csv, gzip, functools, statistics, datetime as dt
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
def _rows(name):
    op = gzip.open if name.endswith("gz") else open
    with op(D / name, "rt") as h:
        return list(csv.DictReader(h))
@functools.lru_cache(None)
def table(name): return _rows(name)
@functools.lru_cache(None)
def pm():
    by_time, by_slot = {}, {}
    for r in table("pm_15min.csv.gz"):
        by_time[(r["cell"], r["ts"])] = r
        by_slot.setdefault((r["cell"], r["ts"][11:]), []).append(r)
    return by_time, by_slot
def kpi_ratios(cell, at):
    """Current value / median at the same time of day. None if the sample is missing."""
    by_time, by_slot = pm()
    cur = by_time.get((cell, at))
    if cur is None: return None
    hist = by_slot[(cell, at[11:])]
    out = {}
    for k in cur:
        if k not in ("ts", "cell"):
            base = statistics.median(float(r[k]) for r in hist)
            out[k] = round(float(cur[k]) / base, 2) if base else 1.0
    return out
def recent(name, cell, at, minutes=120):
    lo = (dt.datetime.fromisoformat(at) - dt.timedelta(minutes=minutes)).isoformat()
    return [r for r in table(name) if r["cell"] == cell and lo <= r["ts"] <= at]
def in_maintenance(cell, at):
    return any(r["cell"] == cell and r["start"] <= at < r["end"] for r in table("maintenance.csv"))
def neighbours(cell):
    topo = table("topology.csv")
    agg = next(r["agg_router"] for r in topo if r["cell"] == cell)
    return [r["cell"] for r in topo if r["agg_router"] == agg and r["cell"] != cell]
