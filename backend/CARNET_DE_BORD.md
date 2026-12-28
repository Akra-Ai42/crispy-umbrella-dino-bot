# Carnet de bord — Dino (backend)

## chantier/back/dino — durcissement POC → prod

### Brique 1 — Archi hexagonale
- **Décision** : éclater `backend/main.py` (164 lignes) en `core/` (domaine) + `adapters/` (I/O).
  - core = schemas, safety (bouclier enfants), persona, ports, service
  - adapters = llm (Together / OpenRouter via httpx), memory (historique RAM)
- Contrat d'API **inchangé** : `POST /api/chat`, `GET /api/health` (+ alias `/health`).

### Brique 2 — Durcissement
- **CORS** : `allow_origins=["*"]` → liste blanche depuis `ALLOWED_ORIGINS`.
- **Secrets** : tout via `.env` (+ `.env.example`). Rien en dur.
- **requirements.txt dégraissé** : retiré mongo/motor/boto3/pandas/numpy/jose/bcrypt
  (importés nulle part dans le code réel).
- Fallbacks d'erreur **en personnage** conservés (« Par mes écailles ! »).

### Brique 3 — Tests + contrat
- **pytest** : 14 tests verts (safety, persona, service, api), LLM mocké (zéro réseau).
- **openapi.json** généré et versionné.

### Prochaine
- Brancher l'adaptateur LLM sur **OpenRouter** (`OPENROUTER_API_KEY`), puis GPU stable → **Qwen 2.5 32B** (Rick), sans toucher au domaine.
- Sécurité : pré-filtre en **mots entiers** + normalisation des accents.
- Confidentialité : **hacher le prénom** au lieu de le stocker en clair.
