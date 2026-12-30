# Dino — backend (FastAPI, hexagonal, v2)

Vérificateur de faits pour enfants : un dinosaure mentor, bienveillant, sûr et multilingue.

## Lancer en local
```bash
cd backend
cp .env.example .env            # OPENROUTER_API_KEY + ALLOWED_ORIGINS
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

## API
- `POST /api/chat` — `{message,name,age}` → `{response, verdict, confidence, lang, suggestions}`
- `POST /api/chat/stream` — idem en **SSE** (effet typing)
- `POST /api/tts` — `{text}` → `audio/mpeg` (voix de Dino ; 503 si non configuré)
- `GET  /api/parent/summary` — activité **anonymisée** (prénoms hachés)
- `GET  /api/health` (+ `/health`)

## Tests
```bash
pytest backend/tests -q
```

## Architecture
```
backend/
  config.py        settings (.env) : LLM OpenRouter, TTS, SQLite, rate-limit
  core/            domaine (sans I/O)
    schemas.py     contrat d'API (ChatOutput enrichi)
    safety.py      bouclier enfants : mots entiers + accents (NE PAS affaiblir)
    persona.py     system prompt (verdict/rebonds, langue, verbosité par âge)
    lang.py        détection de langue
    parsing.py     parse la réponse structurée du modèle
    ports.py       interfaces LLM / historique / TTS
    service.py     orchestration : langue → sécurité → mémoire → LLM → garde-fou sortie
  adapters/
    llm.py         OpenRouter (generate + stream)
    memory.py      historique RAM ou SQLite (prénom haché)
    tts.py         voix (compatible OpenAI /audio/speech)
  main.py          FastAPI (routes, CORS, rate-limit, service du front)
  tests/           pytest (29 tests)
```
