"""Adaptateur voix (TTS) : compatible OpenAI /audio/speech. Implémente TTSPort."""
import logging

import httpx

from ..config import Settings

logger = logging.getLogger("DinoBot")


class TTSClient:
    def __init__(self, settings: Settings):
        self.s = settings

    async def speak(self, text: str, lang: str = "fr") -> bytes:
        if not self.s.tts_api_key:
            raise RuntimeError("TTS non configuré (TTS_API_KEY manquante)")
        async with httpx.AsyncClient() as client:
            r = await client.post(
                self.s.tts_api_url,
                headers={"Authorization": f"Bearer {self.s.tts_api_key}", "Content-Type": "application/json"},
                json={"model": self.s.tts_model, "voice": self.s.tts_voice, "input": text},
                timeout=self.s.request_timeout,
            )
        if r.status_code != 200:
            raise RuntimeError(f"TTS {r.status_code} : {r.text[:120]}")
        return r.content
