"""Adaptateurs d'historique : RAM (volatile) ou SQLite (persistant, prénom déjà haché)."""
import sqlite3
import threading
import time
from collections import deque
from datetime import datetime, timezone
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

    def summary(self):
        return [{"child": u[:8], "messages": len(q) // 2, "last_seen": None} for u, q in self._store.items()]


class SqliteHistory:
    def __init__(self, path: str = "dino.db", maxlen: int = 5, retention_days: int = 30):
        self.path = path
        self.maxlen = maxlen
        self.retention = retention_days * 86400
        self._lock = threading.Lock()
        with self._conn() as c:
            c.execute("CREATE TABLE IF NOT EXISTS history (uid TEXT, role TEXT, content TEXT, ts REAL)")
            c.execute("CREATE INDEX IF NOT EXISTS idx_uid ON history(uid)")

    def _conn(self):
        return sqlite3.connect(self.path)

    def get(self, user_id: str) -> List[Message]:
        with self._conn() as c:
            rows = c.execute(
                "SELECT role, content FROM history WHERE uid=? ORDER BY ts DESC LIMIT ?",
                (user_id, self.maxlen * 2),
            ).fetchall()
        return [{"role": r, "content": ct} for r, ct in reversed(rows)]

    def append(self, user_id: str, role: str, content: str) -> None:
        now = time.time()
        with self._lock, self._conn() as c:
            c.execute("INSERT INTO history VALUES (?,?,?,?)", (user_id, role, content, now))
            c.execute("DELETE FROM history WHERE ts < ?", (now - self.retention,))

    def summary(self):
        with self._conn() as c:
            rows = c.execute(
                "SELECT uid, COUNT(*), MAX(ts) FROM history GROUP BY uid ORDER BY MAX(ts) DESC"
            ).fetchall()
        out = []
        for uid, n, ts in rows:
            last = datetime.fromtimestamp(ts, timezone.utc).isoformat() if ts else None
            out.append({"child": uid[:8], "messages": int(n) // 2, "last_seen": last})
        return out
