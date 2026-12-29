"""Analyse la réponse structurée du modèle -> (réponse, verdict, rebonds)."""
import re

_VERDICT_RE = re.compile(r"VERDICT\s*:\s*(.+)", re.IGNORECASE)
_REPONSE_RE = re.compile(r"R[ÉE]PONSE\s*:\s*([\s\S]*?)(?:\nREBONDS\s*:|$)", re.IGNORECASE)
_REBONDS_RE = re.compile(r"REBONDS\s*:\s*(.+)", re.IGNORECASE)


def parse_structured(raw: str):
    text = (raw or "").strip()
    response, verdict, suggestions = text, None, []

    r = _REPONSE_RE.search(text)
    if r:
        response = r.group(1).strip()

    m = _VERDICT_RE.search(text)
    if m:
        key = m.group(1).strip().upper().split("\n")[0]
        key = key.replace("É", "E").replace("È", "E").replace("À", "A")
        if "VRAI" in key:
            verdict = "VRAI"
        elif "FAUX" in key:
            verdict = "FAUX"
        elif "VERIF" in key:
            verdict = "À VÉRIFIER"

    s = _REBONDS_RE.search(text)
    if s:
        suggestions = [x.strip() for x in s.group(1).split("|") if x.strip()][:3]

    return response, verdict, suggestions
