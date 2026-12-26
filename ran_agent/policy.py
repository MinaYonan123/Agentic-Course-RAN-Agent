"""Ask OPA. Any error means deny."""
import json, os, urllib.request
def allow(doc):
    url = os.getenv("OPA_URL", "http://localhost:8181") + "/v1/data/ran/change/allow"
    try:
        req = urllib.request.Request(url, json.dumps({"input": doc}).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=3) as r:
            return json.load(r).get("result") is True
    except Exception:
        return False
