import os
os.environ["RATE_LIMIT"] = "100000"  # ne pas déclencher le rate-limit pendant la suite

from fastapi.testclient import TestClient
from backend import main


class FakeLLM:
    async def generate(self, messages):
        return "VERDICT: FAUX\nRÉPONSE: Non, c'est faux.\nREBONDS: a | b"

    async def stream(self, messages):
        for t in ["Non", "..."]:
            yield t


main.service.llm = FakeLLM()
client = TestClient(main.app)


def test_health():
    j = client.get("/api/health").json()
    assert j["status"] == "healthy" and "tts" in j
    assert client.get("/health").status_code == 200


def test_demande_prenom():
    assert "prénom" in client.post("/api/chat", json={"message": "hi", "name": "", "age": 0}).json()["response"].lower()


def test_demande_age():
    assert "âge" in client.post("/api/chat", json={"message": "hi", "name": "Lina", "age": 0}).json()["response"].lower()


def test_chat_verdict():
    j = client.post("/api/chat", json={"message": "la terre est plate ?", "name": "Lina", "age": 9}).json()
    assert j["verdict"] == "FAUX"
    assert j["response"] == "Non, c'est faux."
    assert j["suggestions"] == ["a", "b"]


def test_parent_summary():
    r = client.get("/api/parent/summary")
    assert r.status_code == 200 and "children" in r.json()


def test_tts_sans_cle():
    assert client.post("/api/tts", json={"text": "salut"}).status_code == 503


def test_stream_endpoint():
    with client.stream("POST", "/api/chat/stream", json={"message": "salut", "name": "Lina", "age": 9}) as r:
        assert r.status_code == 200


def test_rate_limiter_logic(monkeypatch):
    import dataclasses
    from fastapi import HTTPException
    monkeypatch.setattr(main, "settings", dataclasses.replace(main.settings, rate_limit=2, rate_window=60))
    main._RL.clear()

    class Req:
        class client:
            host = "unit-test"

    main.rate_limit(Req())
    main.rate_limit(Req())
    try:
        main.rate_limit(Req())
        assert False, "aurait dû lever 429"
    except HTTPException as e:
        assert e.status_code == 429
