"""Configuration centrale — tout vient de l'environnement (.env)."""
import os
from functools import lru_cache
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    # --- LLM (OpenRouter par défaut, compatible Together/OpenAI) ---
    llm_api_key: str = ""
    llm_api_url: str = "https://openrouter.ai/api/v1/chat/completions"
    model: str = "qwen/qwen-2.5-32b-instruct"
    temperature: float = 0.6
    max_tokens: int = 320
    request_timeout: float = 30.0
    # --- produit ---
    history_size: int = 5
    suggestions: bool = True
    default_lang: str = "fr"
    allowed_origins: tuple = field(default_factory=tuple)
    # --- persistance ---
    history_backend: str = "memory"   # "memory" | "sqlite"
    sqlite_path: str = "dino.db"
    retention_days: int = 30
    # --- voix (TTS, compatible OpenAI /audio/speech) ---
    tts_api_key: str = ""
    tts_api_url: str = "https://api.openai.com/v1/audio/speech"
    tts_model: str = "tts-1"
    tts_voice: str = "fable"
    # --- anti-abus ---
    rate_limit: int = 30
    rate_window: int = 60
    port: int = 8000

    @property
    def llm_ready(self) -> bool:
        return bool(self.llm_api_key)

    @property
    def tts_ready(self) -> bool:
        return bool(self.tts_api_key)


def _origins(raw: str) -> tuple:
    items = [o.strip() for o in raw.split(",") if o.strip() and o.strip() != "*"]
    return tuple(items) or ("http://localhost:3000",)


def _bool(raw: str, default: bool) -> bool:
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on", "oui")


@lru_cache
def get_settings() -> Settings:
    key = os.getenv("OPENROUTER_API_KEY") or os.getenv("API_TOKEN_TOGETHER") or ""
    return Settings(
        llm_api_key=key,
        llm_api_url=os.getenv("LLM_API_URL", "https://openrouter.ai/api/v1/chat/completions"),
        model=os.getenv("DINO_MODEL", "qwen/qwen-2.5-32b-instruct"),
        suggestions=_bool(os.getenv("DINO_SUGGESTIONS"), True),
        allowed_origins=_origins(os.getenv("ALLOWED_ORIGINS", "")),
        history_backend=os.getenv("HISTORY_BACKEND", "memory"),
        sqlite_path=os.getenv("SQLITE_PATH", "dino.db"),
        retention_days=int(os.getenv("RETENTION_DAYS", "30")),
        tts_api_key=os.getenv("TTS_API_KEY", ""),
        tts_api_url=os.getenv("TTS_API_URL", "https://api.openai.com/v1/audio/speech"),
        tts_model=os.getenv("TTS_MODEL", "tts-1"),
        tts_voice=os.getenv("TTS_VOICE", "fable"),
        rate_limit=int(os.getenv("RATE_LIMIT", "30")),
        rate_window=int(os.getenv("RATE_WINDOW", "60")),
        port=int(os.getenv("PORT", "8000")),
    )
