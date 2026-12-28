"""Data gate: python -m ran_agent.quality"""
from .data import table
def report():
    pm = table("pm_15min.csv.gz")
    keys = {(r["cell"], r["ts"]) for r in pm}
    cells, times = {k[0] for k in keys}, {k[1] for k in keys}
    return {"rows": len(pm), "cells": len(cells), "duplicates": len(pm) - len(keys),
            "missing": len(cells) * len(times) - len(keys),
            "bad_percent": sum(not 0 <= float(r["availability_pct"]) <= 100.5 for r in pm)}
if __name__ == "__main__": print(report())
