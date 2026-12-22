import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")


def test_ask_with_mock_and_question_id():
    from fastapi.testclient import TestClient
    from api.app import app
    c = TestClient(app)
    assert c.get("/health").json()["graph_nodes"] == 132
    assert len(c.get("/tools").json()) == 6 and len(c.get("/questions").json()) == 43
    r = c.post("/ask", json={"question_id": "fin-029", "model": "mock-oracle"}).json()
    assert r["correct"] is True and r["trace"][0]["tool"] == "find_entity" and r["steps"] == 2
    assert c.post("/ask", json={"model": "mock-oracle"}).status_code == 422
    assert c.post("/ask", json={"question_id": "fin-999", "model": "mock-oracle"}).status_code == 404
