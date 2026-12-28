"""Adaptateur mémoire : historique court en RAM (par utilisateur). Implémente HistoryPort.

Note : volatile (perdu au redémarrage). Suffisant pour la mémoire courte.
Pour persister, remplacer cet adaptateur sans toucher au domaine.
"""
from collections import deque
from typing import Dict, Deque, List

from ..core.ports import Message


class InMemoryHistory:
    def __init__(self, maxlen: int = 5):
        self.maxlen = maxlen
        self._store: Dict[str, Deque[Message]] = {}

    def get(self, user_id: str) -> List[Message]:
        return list(self._store.get(user_id, ()))

    def append(self, user_id: str, role: str, content: str) -> None:
        if user_id not in self._store:
            self._store[user_id] = deque(maxlen=self.maxlen)
        self._store[user_id].append({"role": role, "content": content})
