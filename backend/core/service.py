"""Orchestration du domaine : langue -> sécurité -> mémoire -> LLM -> garde-fou sortie."""
import hashlib
import logging

from .safety import is_safe, SAFE_REDIRECT
from .persona import level_for_age, system_prompt
from .lang import detect_language
from .parsing import parse_structured
from .schemas import ChatOutput
from .ports import LLMPort, HistoryPort

logger = logging.getLogger("DinoBot")

ERR_GENERIC = "Mes excuses... Mon esprit s'est un peu embrouillé. Pourriez-vous répéter votre requête ?"
ERR_TECH = "Par mes écailles ! Un petit nuage technique cache ma réponse. Réessayons dans un instant ?"


def _uid(name: str) -> str:
    """Identifiant haché (confidentialité : jamais le prénom en clair en base)."""
    return hashlib.sha256((name or "").strip().lower().encode("utf-8")).hexdigest()[:16]


def _confidence(verdict):
    if verdict in ("VRAI", "FAUX"):
        return 0.85
    if verdict == "À VÉRIFIER":
        return 0.4
    return None


class DinoService:
    def __init__(self, llm: LLMPort, history: HistoryPort, suggestions: bool = True, default_lang: str = "fr"):
        self.llm = llm
        self.history = history
        self.suggestions = suggestions
        self.default_lang = default_lang

    def _messages(self, name, message, age, lang, structured):
        level = level_for_age(age)
        msgs = [{"role": "system", "content": system_prompt(name, level, age, lang, self.suggestions, structured)}]
        msgs.extend(self.history.get(_uid(name)))
        msgs.append({"role": "user", "content": message})
        return msgs

    async def chat(self, name, message, age) -> ChatOutput:
        lang = detect_language(message, self.default_lang)
        if not is_safe(message):
            logger.warning("SÉCURITÉ (entrée) bloquée pour un sujet proscrit")
            return ChatOutput(response=SAFE_REDIRECT, lang=lang)

        msgs = self._messages(name, message, age, lang, structured=True)
        try:
            raw = await self.llm.generate(msgs)
        except Exception as exc:
            logger.error("Erreur LLM Dino Bot: %s", exc)
            return ChatOutput(response=ERR_TECH, lang=lang)
        if not raw:
            return ChatOutput(response=ERR_GENERIC, lang=lang)

        response, verdict, suggestions = parse_structured(raw)
        # Garde-fou de SORTIE : on filtre aussi la réponse du modèle.
        if not is_safe(response):
            logger.warning("SÉCURITÉ (sortie) : réponse du modèle filtrée")
            return ChatOutput(response=SAFE_REDIRECT, lang=lang)

        uid = _uid(name)
        self.history.append(uid, "user", message)
        self.history.append(uid, "assistant", response)
        return ChatOutput(
            response=response, verdict=verdict, confidence=_confidence(verdict),
            lang=lang, suggestions=suggestions if self.suggestions else [],
        )

    async def stream(self, name, message, age):
        """Flux de tokens (texte simple) pour l'effet 'typing'. Sécurité entrée + sortie."""
        lang = detect_language(message, self.default_lang)
        if not is_safe(message):
            yield SAFE_REDIRECT
            return
        msgs = self._messages(name, message, age, lang, structured=False)
        collected = []
        try:
            async for tok in self.llm.stream(msgs):
                collected.append(tok)
                yield tok
        except Exception as exc:
            logger.error("Erreur LLM (stream): %s", exc)
            yield " " + ERR_TECH
            return
        full = "".join(collected).strip()
        if full and is_safe(full):
            uid = _uid(name)
            self.history.append(uid, "user", message)
            self.history.append(uid, "assistant", full)
