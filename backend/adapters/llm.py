"""Adaptateur LLM : OpenRouter (compatible OpenAI/Together) via httpx. generate + stream."""
import json
import logging
from typing import Sequence, AsyncIterator

import httpx

from ..config import Settings
from ..core.ports import Message

logger = logging.getLogger("DinoBot")


class OpenRouterLLM:
    def __init__(self, settings: Settings):
        self.s = settings

    def _headers(self):
        return {"Authorization": f"Bearer {self.s.llm_api_key}", "Content-Type": "application/json"}

    def _payload(self, messages, stream):
        return {
            "model": self.s.model, "messages": list(messages),
            "temperature": self.s.temperature, "max_tokens": self.s.max_tokens, "stream": stream,
        }

    async def generate(self, messages: Sequence[Message]) -> str:
        if not self.s.llm_api_key:
            logger.warning("Pas de clé LLM : réponse générique.")
            return ""
        async with httpx.AsyncClient() as client:
            r = await client.post(self.s.llm_api_url, headers=self._headers(),
                                  json=self._payload(messages, False), timeout=self.s.request_timeout)
        if r.status_code != 200:
            logger.error("LLM %s : %s", r.status_code, r.text[:200])
            return ""
        return r.json()["choices"][0]["message"]["content"].strip()

    async def stream(self, messages: Sequence[Message]) -> AsyncIterator[str]:
        if not self.s.llm_api_key:
            yield ""
            return
        async with httpx.AsyncClient(timeout=self.s.request_timeout) as client:
            async with client.stream("POST", self.s.llm_api_url, headers=self._headers(),
                                     json=self._payload(messages, True)) as r:
                async for line in r.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        delta = json.loads(data)["choices"][0]["delta"].get("content")
                    except Exception:
                        delta = None
                    if delta:
                        yield delta
