"""Ports du domaine (interfaces) — les adaptateurs les implémentent."""
from typing import Protocol, Sequence, List, Dict

Message = Dict[str, str]  # {"role": ..., "content": ...}


class LLMPort(Protocol):
    async def generate(self, messages: Sequence[Message]) -> str:
        """Retourne la réponse du modèle, ou '' si indisponible."""
        ...


class HistoryPort(Protocol):
    def get(self, user_id: str) -> List[Message]: ...
    def append(self, user_id: str, role: str, content: str) -> None: ...
