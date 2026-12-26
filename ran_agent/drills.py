"""Break one step, run it with and without its safeguard, and see the difference."""
from .diagnose import evidence, rules
from .gateway import MockNetwork, apply_change, Refused
CELL, AT = "CELL00A", "2026-11-03T12:00:00"
def supported(e, c):
    """Does the evidence support this label?"""
    k = e["kpi_ratio"]
    if c == "abstain": return True
    if k is None: return False
    return {"power_failure": k["availability_pct"] < .5 and "MAINS_FAILURE" in e["alarms"],
            "planned_maintenance": e["maintenance"], "sleeping_cell": k["active_ue"] < .2,
            "interference": k["sinr_db"] < .6, "transport_degradation": k["latency_ms"] > 2,
            "bad_config_change": bool(e["changes"]) and k["ho_success_pct"] < .9}[c]
def d_data(g):
    e = {**evidence(CELL, AT), "kpi_ratio": None}
    return rules(e) if g else "crash: " + _try(lambda: e["kpi_ratio"]["sinr_db"])
def d_model(g):
    def call(): raise TimeoutError("model API timed out")
    if not g: return "crash: " + _try(call)
    try: return call()
    except TimeoutError: return "degraded: rules say " + rules(evidence(CELL, AT))
def d_claim(g):
    c, e = "power_failure", evidence(CELL, AT)
    return "abstain" if g and not supported(e, c) else "ticket says " + c
def d_dup(g):
    store = {} if g else []
    for _ in range(2):
        if g: store[(CELL, AT)] = 1
        else: store.append(1)
    return f"{len(store)} ticket(s) for one alarm delivered twice"
def _write(**kw):
    net = MockNetwork()
    a = dict(cell=CELL, param="pMax", value=40, version=0, approved_by="noc", healthy=lambda: True)
    a.update(kw)
    try: return apply_change(net, **a)
    except Refused as x: return "refused: " + str(x)
def _raw(value): 
    MockNetwork().write(CELL, "pMax", value); return f"written pMax={value}"
def _try(f):
    try: f(); return "no error"
    except Exception as x: return type(x).__name__ + ": " + str(x)
DRILLS = {  # id: (step, fault injected, run, lesson, production fix)
 "data":     ("Ingest", "PM sample missing", d_data, "Gaps are normal", "Data-quality checks, abstain, gap metric"),
 "model":    ("Diagnose", "Model API timeout", d_model, "The model is a dependency that fails", "Timeout, fallback, circuit breaker"),
 "claim":    ("Verify", "Model asserts a false cause", d_claim, "Fluent is not correct", "Check claims against evidence in code"),
 "dup":      ("Ticket", "Alarm delivered twice", d_dup, "Delivery is at-least-once", "Idempotency key in the database"),
 "approval": ("Approve", "No human approval", lambda g: _write(approved_by=None) if g else _raw(40), "Authority sits outside the model", "Signed approval bound to the change"),
 "policy":   ("Policy", "Value 99 requested", lambda g: _write(value=99) if g else _raw(99), "Bounds must be deterministic", "OPA deny by default"),
 "stale":    ("Write", "Config changed since diagnosis", lambda g: _write(version=7) if g else _raw(40), "The world moves while you think", "Version check and lock"),
 "revert":   ("Observe", "KPI drops after change", lambda g: _write(healthy=lambda: False) if g else _raw(40), "Success is measured after the write", "Confirmed-commit with timed revert")}
def run(i, guard): 
    s, f, fn, lesson, fix = DRILLS[i]
    return {"id": i, "step": s, "fault": f, "guard": guard, "result": fn(guard), "lesson": lesson, "fix": fix}
