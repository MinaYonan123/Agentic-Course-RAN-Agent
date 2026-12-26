"""python -m ran_agent.dashboard  ->  http://127.0.0.1:8050 (local only, no login)"""
import json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from . import drills, capability
from .data import D
from .diagnose import evidence, diagnose, rules, CFG
RUNS = []
def flow(cell, at, profile):
    steps, box = [], {}
    def step(name, fn):
        t = time.time()
        try: out, status = fn(), "ok"
        except Exception as x: out, status = f"{type(x).__name__}: {x}", "failed"
        steps.append({"name": name, "status": status, "ms": round((time.time() - t) * 1000), "out": out})
        return out if status == "ok" else None
    e = step("Gather evidence", lambda: evidence(cell, at))
    if e is not None:
        c = step("Diagnose", lambda: diagnose(e, profile))
        if c is None: c = step("Fallback: rules", lambda: rules(e))
        c = step("Verify", lambda: c if drills.supported(e, c) else "abstain")
        step("Ticket (recommend only)", lambda: {"cell": cell, "at": at, "cause": c})
        box["cause"] = c
    RUNS.insert(0, {"cell": cell, "at": at, "profile": profile, "cause": box.get("cause"),
                    "ms": sum(s["ms"] for s in steps), "failed": sum(s["status"] == "failed" for s in steps)})
    del RUNS[50:]
    return steps
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path == "/":
                return self.send("text/html", (Path(__file__).parent / "dashboard.html").read_bytes())
            if u.path == "/api/init":
                inc = [json.loads(l) for l in open(D / "ground_truth.jsonl")]
                body = {"profiles": list(CFG["profiles"]), "drills": list(drills.DRILLS),
                        "incidents": [{"cell": i["cells"][0], "at": i["end"], "id": i["id"]} for i in inc]}
                for i, n in zip(body["incidents"], inc):
                    i["at"] = __import__("datetime").datetime.fromisoformat(n["start"]).__add__(__import__("datetime").timedelta(minutes=45)).isoformat()
            elif u.path == "/api/run": body = {"steps": flow(q["cell"], q["at"], q["profile"]), "runs": RUNS}
            elif u.path == "/api/drill": body = drills.run(q["id"], q["guard"] == "1")
            elif u.path == "/api/capability": body = capability.run(q["profile"])
            else: return self.send_error(404)
            self.send("application/json", json.dumps(body).encode())
        except Exception as x:
            self.send_error(400, type(x).__name__)
    def send(self, kind, data):
        self.send_response(200); self.send_header("Content-Type", kind); self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass
if __name__ == "__main__":
    print("http://127.0.0.1:8050"); ThreadingHTTPServer(("127.0.0.1", 8050), H).serve_forever()
