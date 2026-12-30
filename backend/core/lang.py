"""Détection de langue (heuristique simple, suffisante pour aiguiller le prompt)."""
import re

_ARABIC = re.compile(r"[\u0600-\u06FF]")


def detect_language(text: str, default: str = "fr") -> str:
    """Retourne 'ar' si le texte est en écriture arabe (arabe/darija), sinon default."""
    return "ar" if _ARABIC.search(text or "") else default
