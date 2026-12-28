"""One incident end to end: python -m ran_agent.story   (mock network, lab approver)"""
import datetime as dt, json, os, secrets
from . import auth, data
from .gateway import MockNetwork, apply_change
from .graph import app
CELL, START = "CELL06C", dt.datetime(2026, 11, 5, 5)
def at(minutes): return (START + dt.timedelta(minutes=minutes)).isoformat()
def change_request(ticket):
    """Code, not the model, builds the rollback from the change log."""
    if ticket["probable_cause"] != "bad_config_change": return None
    c = ticket["evidence"]["changes"][-1]
    return {"id": f"CR-{c['cell']}-{c['ts']}", "cell": c["cell"], "param": c["parameter"],
            "value": int(c["old"]), "current": int(c["new"])}
def run():
    os.environ.setdefault("APPROVAL_KEY", secrets.token_hex(32))
    ticket = app.invoke({"cell": CELL, "at": at(45)})["ticket"]
    cr = change_request(ticket)
    if cr is None: return {"ticket": ticket, "outcome": "no automated action"}
    who = auth.approver(auth.issue("lab-noc", cr["id"]), cr["id"])
    net = MockNetwork(); net.write(cr["cell"], cr["param"], cr["current"])
    def healthy():  # replays data after the fault window; the mock cannot change KPIs
        return data.kpi_ratios(CELL, at(165))["ho_success_pct"] >= .9
    result = apply_change(net, cr["cell"], cr["param"], cr["value"], 1, who, healthy)
    return {"ticket": ticket, "change_request": cr, "approver": who, "outcome": result}
if __name__ == "__main__": print(json.dumps(run(), indent=1))
