from fastapi.testclient import TestClient
from backend import main


class FakeLLM:
    async def generate(self, messages):
        return "Réponse de test."


main.service.llm = FakeLLM()
client = TestClient(main.app)


def test_health():
    for path in ("/api/health", "/health"):
        r = client.get(path)
        assert r.status_code == 200
        assert r.json()["status"] == "healthy"


def test_demande_prenom():
    r = client.post("/api/chat", json={"message": "hi", "name": "", "age": 0})
    assert "prénom" in r.json()["response"].lower()


def test_demande_age():
    r = client.post("/api/chat", json={"message": "hi", "name": "Lina", "age": 0})
    assert "âge" in r.json()["response"].lower()


def test_chat_repond():
    r = client.post("/api/chat", json={"message": "Bonjour", "name": "Lina", "age": 8})
    assert r.status_code == 200
    assert r.json()["response"] == "Réponse de test."
