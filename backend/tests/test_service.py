import asyncio
from backend.core.service import DinoService, ERR_TECH, ERR_GENERIC, _uid
from backend.core.safety import SAFE_REDIRECT
from backend.adapters.memory import InMemoryHistory


class FakeLLM:
    def __init__(self, reply="VERDICT: VRAI\nRÉPONSE: Oui mon ami !\nREBONDS: a | b", boom=False):
        self.reply, self.boom, self.calls = reply, boom, []

    async def generate(self, messages):
        self.calls.append(list(messages))
        if self.boom:
            raise RuntimeError("panne")
        return self.reply

    async def stream(self, messages):
        for t in ["Oui ", "mon ", "ami"]:
            yield t


def _collect(agen):
    async def run():
        return [x async for x in agen]
    return asyncio.run(run())


def test_securite_entree_court_circuite():
    llm = FakeLLM()
    out = asyncio.run(DinoService(llm, InMemoryHistory()).chat("Lina", "parle de drogue", 8))
    assert out.response == SAFE_REDIRECT
    assert llm.calls == []


def test_happy_path_verdict_et_memoire():
    hist = InMemoryHistory()
    out = asyncio.run(DinoService(FakeLLM(), hist).chat("Lina", "la terre tourne ?", 8))
    assert out.response == "Oui mon ami !"
    assert out.verdict == "VRAI"
    assert out.suggestions == ["a", "b"]
    assert len(hist.get(_uid("Lina"))) == 2


def test_garde_fou_de_sortie():
    llm = FakeLLM(reply="VERDICT: —\nRÉPONSE: parlons de violence et de guerre")
    out = asyncio.run(DinoService(llm, InMemoryHistory()).chat("X", "raconte une histoire", 10))
    assert out.response == SAFE_REDIRECT


def test_erreur_technique():
    out = asyncio.run(DinoService(FakeLLM(boom=True), InMemoryHistory()).chat("X", "salut", 10))
    assert out.response == ERR_TECH


def test_reponse_vide_generique():
    out = asyncio.run(DinoService(FakeLLM(reply=""), InMemoryHistory()).chat("X", "salut", 10))
    assert out.response == ERR_GENERIC


def test_stream():
    toks = _collect(DinoService(FakeLLM(), InMemoryHistory()).stream("X", "salut", 10))
    assert "".join(toks).strip() == "Oui mon ami"


def test_sqlite_history(tmp_path):
    from backend.adapters.memory import SqliteHistory
    h = SqliteHistory(str(tmp_path / "t.db"), maxlen=5)
    h.append("u1", "user", "salut")
    h.append("u1", "assistant", "coucou")
    assert len(h.get("u1")) == 2
    s = h.summary()
    assert s and s[0]["messages"] == 1
