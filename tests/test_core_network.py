from ran_agent.core_scenarios import *
def test_core():
    for d, want in CASES.values():
        assert triage({**BASE, **d}) == want
