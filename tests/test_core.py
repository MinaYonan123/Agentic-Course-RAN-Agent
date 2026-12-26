import pytest
from ran_agent.gateway import MockNetwork, apply_change, Refused
from ran_agent.graph import app
def change(net, **kw):
    a = dict(cell="CELL00A", param="a3Offset", value=2, version=0, approved_by="noc", healthy=lambda: True)
    a.update(kw)
    return apply_change(net, **a)
@pytest.mark.parametrize("bad", [{"approved_by": None}, {"value": 99}, {"param": "x"}, {"version": 5}])
def test_refused_writes_nothing(bad):
    net = MockNetwork()
    with pytest.raises(Refused): change(net, **bad)
    assert net.values == {}
def test_revert():
    net = MockNetwork()
    assert change(net, healthy=lambda: False) == "reverted"
    assert net.read("CELL00A", "a3Offset")[0] == 0
def test_missing_data_abstains():
    assert app.invoke({"cell": "CELL00A", "at": "2030-01-01T00:00:00"})["cause"] == "abstain"
