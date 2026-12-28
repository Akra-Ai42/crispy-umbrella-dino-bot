"""Orchestration du domaine : sécurité -> mémoire -> LLM. Sans I/O directe."""
import logging

from .safety import is_safe, SAFE_REDIRECT
from .persona import level_for_age, system_prompt
from .ports import LLMPort, HistoryPort

logger = logging.getLogger("DinoBot")

ERR_GENERIC = "Mes excuses... Mon esprit s'est un peu embrouillé. Pourriez-vous répéter votre requête ?"
ERR_TECH = "Par mes écailles ! Un petit nuage technique cache ma réponse. Réessayons dans un instant ?"


class DinoService:
    def __init__(self, llm: LLMPort, history: HistoryPort):
        self.llm = llm
        self.history = history

    async def chat(self, user_id: str, message: str, name: str, age: int) -> str:
        # 1. Bouclier de sécurité enfants
        if not is_safe(message):
            logger.warning("SÉCURITÉ : sujet sensible bloqué pour %s", name)
            return SAFE_REDIRECT

        # 2. Construction du contexte (persona + mémoire courte)
        level = level_for_age(age)
        messages = [{"role": "system", "content": system_prompt(name, level, age)}]
        messages.extend(self.history.get(user_id))
        messages.append({"role": "user", "content": message})

        # 3. Appel LLM (I/O déléguée à l'adaptateur)
        try:
            reply = await self.llm.generate(messages)
        except Exception as exc:  # erreur réseau / technique
            logger.error("Erreur LLM Dino Bot: %s", exc)
            return ERR_TECH

        if not reply:
            return ERR_GENERIC

        # 4. Mémorisation
        self.history.append(user_id, "user", message)
        self.history.append(user_id, "assistant", reply)
        return reply
