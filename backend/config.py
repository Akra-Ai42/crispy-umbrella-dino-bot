"""Configuration centrale — tout vient de l'environnement (.env), rien en dur."""
import os
from functools import lru_cache
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    together_api_token: str = ""
    together_api_url: str = "https://api.together.xyz/v1/chat/completions"
    model: str = "meta-llama/Llama-3.3-70B-Instruct-Turbo"
    temperature: float = 0.6
    max_tokens: int = 300
    request_timeout: float = 20.0
    history_size: int = 5
    allowed_origins: tuple = field(default_factory=tuple)
    port: int = 8000

    @property
    def llm_ready(self) -> bool:
        return bool(self.together_api_token)


def _origins(raw: str) -> tuple:
    """ALLOWED_ORIGINS = liste séparée par des virgules. Jamais '*'."""
    items = [o.strip() for o in raw.split(",") if o.strip() and o.strip() != "*"]
    return tuple(items) or ("http://localhost:3000",)


@lru_cache
def get_settings() -> Settings:
    return Settings(
        together_api_token=os.getenv("API_TOKEN_TOGETHER", ""),
        together_api_url=os.getenv("TOGETHER_API_URL", "https://api.together.xyz/v1/chat/completions"),
        model=os.getenv("DINO_MODEL", "meta-llama/Llama-3.3-70B-Instruct-Turbo"),
        allowed_origins=_origins(os.getenv("ALLOWED_ORIGINS", "")),
        port=int(os.getenv("PORT", "8000")),
    )
