"""Ports du domaine (interfaces) — les adaptateurs les implémentent."""
from typing import Protocol, Sequence, List, Dict, AsyncIterator

Message = Dict[str, str]


class LLMPort(Protocol):
    async def generate(self, messages: Sequence[Message]) -> str: ...
    def stream(self, messages: Sequence[Message]) -> AsyncIterator[str]: ...


class HistoryPort(Protocol):
    def get(self, user_id: str) -> List[Message]: ...
    def append(self, user_id: str, role: str, content: str) -> None: ...


class TTSPort(Protocol):
    async def speak(self, text: str, lang: str = "fr") -> bytes: ...
