"""One interface, many providers. Add a profile in config/llm.json."""
import json, os, urllib.request
from pathlib import Path
CFG = json.loads((Path(__file__).parent.parent / "config/llm.json").read_text())
def complete(profile, prompt, timeout=30):
    p = CFG["profiles"][profile]
    model = os.getenv(p["model_env"]) or p.get("model")
    if not model: raise RuntimeError("set " + p["model_env"])
    key = os.getenv(p.get("key_env", ""), "")
    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    if p["type"] == "anthropic":
        body["max_tokens"] = 1024
        url, head = p["base_url"] + "/messages", {"x-api-key": key, "anthropic-version": "2023-06-01"}
    else:
        url, head = p["base_url"] + "/chat/completions", {"Authorization": "Bearer " + key}
    req = urllib.request.Request(url, json.dumps(body).encode(), {**head, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.load(r)
    if p["type"] == "anthropic":
        return "".join(b.get("text", "") for b in d["content"]).strip()
    return d["choices"][0]["message"]["content"].strip()
