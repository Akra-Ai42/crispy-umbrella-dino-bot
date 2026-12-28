"""Adaptateur LLM : Together AI via httpx. Implémente LLMPort."""
import logging
from typing import Sequence

import httpx

from ..config import Settings
from ..core.ports import Message

logger = logging.getLogger("DinoBot")


class TogetherLLM:
    def __init__(self, settings: Settings):
        self.s = settings

    async def generate(self, messages: Sequence[Message]) -> str:
        if not self.s.together_api_token:
            logger.warning("Aucune clé API_TOKEN_TOGETHER : réponse générique renvoyée.")
            return ""

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                self.s.together_api_url,
                headers={"Authorization": f"Bearer {self.s.together_api_token}"},
                json={
                    "model": self.s.model,
                    "messages": list(messages),
                    "temperature": self.s.temperature,
                    "max_tokens": self.s.max_tokens,
                },
                timeout=self.s.request_timeout,
            )

        if resp.status_code != 200:
            logger.error("Together AI a répondu %s : %s", resp.status_code, resp.text[:200])
            return ""
        return resp.json()["choices"][0]["message"]["content"].strip()
