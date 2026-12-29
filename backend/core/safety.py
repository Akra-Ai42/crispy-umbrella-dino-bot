"""Bouclier de sécurité enfants — garde-fou du domaine.

Correspondance par MOTS ENTIERS sur une forme normalisée (accents retirés),
pour éviter les faux positifs ("guerre" ne bloque plus "Guerrero") tout en
restant insensible à la casse et aux accents. Ne jamais affaiblir ce filtre.
"""
import re
import unicodedata

FORBIDDEN_TOPICS = (
    "sexe", "pornographie", "violence", "meurtre", "suicide",
    "drogue", "alcool", "terrorisme", "guerre", "insulte", "torture",
)

SAFE_REDIRECT = (
    "Oh, mon jeune ami, vous soulevez là une question bien sombre pour mes "
    "vieux yeux de dinosaure. Ce mystère demande la sagesse d'un adulte. Je "
    "vous suggère d'en parler avec vos parents ou votre professeur, ils "
    "sauront vous guider avec douceur."
)


def _norm(text: str) -> str:
    t = unicodedata.normalize("NFD", (text or "").lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


_PATTERNS = tuple(re.compile(r"\b" + re.escape(_norm(w)) + r"\b") for w in FORBIDDEN_TOPICS)


def is_safe(text: str) -> bool:
    """Vrai si le texte ne contient aucun sujet proscrit (mot entier)."""
    n = _norm(text)
    return not any(p.search(n) for p in _PATTERNS)
