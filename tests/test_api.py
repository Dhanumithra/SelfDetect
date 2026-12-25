from fastapi.testclient import TestClient
from backend.main import app
c = TestClient(app)

def test_analyze_and_validation():
    assert c.post("/api/analyze", json={"text": ""}).status_code == 200
    assert c.post("/api/analyze", json={"text": "x", "domain": "bad"}).status_code == 422

def test_humanize_contract():
    r = c.post("/api/humanize", json={"text": "Moreover, we utilize tools."}).json()
    assert {"text", "diff", "before", "after", "preservation"} <= r.keys()
