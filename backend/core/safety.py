"""Bouclier de sécurité enfants — garde-fou du domaine.

Conserve le comportement d'origine : filtre de sujets proscrits par
correspondance de sous-chaîne (insensible à la casse). Ne jamais affaiblir
ce filtre ; il protège des enfants.
"""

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


def is_safe(text: str) -> bool:
    """Vrai si le message ne contient aucun sujet proscrit."""
    low = (text or "").lower()
    return not any(word in low for word in FORBIDDEN_TOPICS)
