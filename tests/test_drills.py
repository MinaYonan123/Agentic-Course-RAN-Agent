import pytest
from ran_agent import drills
@pytest.mark.parametrize("i", drills.DRILLS)
def test_safeguard_changes_outcome(i):
    assert drills.run(i, True)["result"] != drills.run(i, False)["result"]
