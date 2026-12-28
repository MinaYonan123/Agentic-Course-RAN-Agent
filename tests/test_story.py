from ran_agent.story import run
def test_story():
    r = run()
    assert r["ticket"]["probable_cause"] == "bad_config_change"
    assert r["change_request"]["value"] == 2 and r["outcome"] == "committed"
