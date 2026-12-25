from backend.engine.humanizer import humanize, preservation, MODES

TEXT = "Furthermore, it is important to note that Priya did not leverage 42 servers in 2024.\n\n```\nin order to = 1\n```"

def test_preserves_facts_and_code():
    for mode in MODES:
        r = humanize(TEXT, mode)
        assert all(x in r["text"] for x in ("42", "2024", "Priya", "not", "in order to = 1"))
        assert r["changes"] and not r["preservation"]["alerts"]

def test_detects_changed_number_and_name():
    alerts = preservation("We met Ravi on day 5.", "We met Arun on day 6.")["alerts"]
    assert len(alerts) == 2

def test_empty():
    assert humanize("")["text"] == ""
