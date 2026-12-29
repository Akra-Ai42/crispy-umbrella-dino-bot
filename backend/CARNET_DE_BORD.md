# Carnet de bord — Dino (backend)

## chantier/back/dino

### Brique 1 — Archi hexagonale
- `main.py` (POC, 164 l.) éclaté en `core/` (domaine) + `adapters/` (I/O).
- Contrat d'API de base **inchangé** : `POST /api/chat`, `GET /api/health` (+ `/health`).

### Brique 2 — Durcissement
- CORS en liste blanche (`ALLOWED_ORIGINS`), secrets via `.env`.
- `requirements.txt` dégraissé (retiré mongo/boto3/pandas/jose inutilisés).
- Fallbacks d'erreur **en personnage** conservés.

### Brique 3 — Tests + contrat
- pytest (safety, persona, service, api), LLM mocké. openapi.json versionné.

### Brique 4 — Features UX (v2)
- **LLM → OpenRouter** (`OPENROUTER_API_KEY`), modèle par défaut **Qwen 2.5 32B** (cible GPU interne). Adaptateur isolé.
- **Verdict structuré** : réponse enrichie `{response, verdict, confidence, lang, suggestions}` — parsing robuste d'un format `VERDICT/RÉPONSE/REBONDS` (repli texte simple si absent).
- **Streaming** `POST /api/chat/stream` (SSE) pour l'effet « typing ».
- **Détection de langue** → répond en **arabe/darija** si l'enfant écrit en arabe.
- **Questions-rebond** cliquables (champ `suggestions`).
- **Voix de Dino** `POST /api/tts` (adaptateur compatible OpenAI, 503 si non configuré).
- **Sécurité renforcée** : pré-filtre en **mots entiers + accents normalisés** (fini « guerre » qui bloque « Guerrero ») + **garde-fou de SORTIE** (on filtre aussi la réponse du modèle).
- **Mémoire persistante** optionnelle (SQLite, `HISTORY_BACKEND=sqlite`), **prénom haché**, rétention configurable.
- **Espace parent** `GET /api/parent/summary` (activité anonymisée).
- **Anti-abus** : rate limiting par IP.

### Prochaine
- Brancher OpenRouter sur le **vLLM du GPU interne** (Qwen local) quand le cluster est stable.
- Front : consommer `verdict`/`suggestions`/stream (chantier front).
