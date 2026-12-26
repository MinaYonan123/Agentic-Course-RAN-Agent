import os, subprocess, sys, time, pytest
from ran_agent import auth, policy
from ran_agent.workflow import execute
os.environ["APPROVAL_KEY"] = "k" * 32
C = {"id": "c1", "cell": "CELL00A", "param": "pMax", "value": 40, "version": 0}
def test_token_bound_to_change():
    assert auth.approver(auth.issue("noc", "c1"), "c1") == "noc"
    with pytest.raises(PermissionError): auth.approver(auth.issue("noc", "c2"), "c1")
def test_policy_down_denies(monkeypatch):
    monkeypatch.setenv("OPA_URL", "http://localhost:1")
    assert execute(C, auth.issue("noc", "c1")) == "denied: policy"
def test_bad_token(): assert execute(C, "junk") == "denied: token"
def test_mcp_path():
    from ran_agent.mcp_client import evidence
    assert evidence("CELL00A", "2026-11-03T12:00:00")["cell"] == "CELL00A"
