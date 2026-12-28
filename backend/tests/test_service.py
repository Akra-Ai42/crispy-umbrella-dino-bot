import asyncio
from backend.core.service import DinoService, ERR_TECH, ERR_GENERIC
from backend.core.safety import SAFE_REDIRECT
from backend.adapters.memory import InMemoryHistory


class FakeLLM:
    def __init__(self, reply="Bonjour !", boom=False):
        self.reply, self.boom, self.calls = reply, boom, []

    async def generate(self, messages):
        self.calls.append(list(messages))
        if self.boom:
            raise RuntimeError("panne réseau")
        return self.reply


def test_securite_court_circuite_le_llm():
    llm = FakeLLM()
    out = asyncio.run(DinoService(llm, InMemoryHistory()).chat("lina", "parle de drogue", "Lina", 8))
    assert out == SAFE_REDIRECT
    assert llm.calls == []  # le LLM n'est jamais appelé sur un sujet proscrit


def test_happy_path_et_memoire():
    llm = FakeLLM(reply="Voici un fait rigolo.")
    hist = InMemoryHistory()
    out = asyncio.run(DinoService(llm, hist).chat("lina", "Bonjour", "Lina", 8))
    assert out == "Voici un fait rigolo."
    assert len(hist.get("lina")) == 2  # user + assistant mémorisés


def test_erreur_technique_reste_en_personnage():
    out = asyncio.run(DinoService(FakeLLM(boom=True), InMemoryHistory()).chat("x", "salut", "X", 10))
    assert out == ERR_TECH


def test_reponse_vide_donne_generique():
    out = asyncio.run(DinoService(FakeLLM(reply=""), InMemoryHistory()).chat("x", "salut", "X", 10))
    assert out == ERR_GENERIC
