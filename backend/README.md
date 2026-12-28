# Dino — backend (FastAPI, architecture hexagonale)

Bot vérificateur de faits pour enfants : un dinosaure mentor, bienveillant et sûr.

## Lancer en local
```bash
cd backend
cp .env.example .env            # renseigner la clé LLM + ALLOWED_ORIGINS
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

## API
- `POST /api/chat` — `{message, name, age}` → `{response}`
- `GET /api/health` (+ `/health`) → `{status, service, llm}`

## Tests
```bash
pytest backend/tests -q
```

## Architecture
```
backend/
  config.py        settings (.env)
  core/            domaine (sans I/O)
    schemas.py     contrat d'API
    safety.py      bouclier enfants (NE PAS affaiblir)
    persona.py     system prompt de Dino
    ports.py       interfaces LLM / historique
    service.py     orchestration : sécurité → mémoire → LLM
  adapters/        I/O
    llm.py         Together AI / OpenRouter via httpx
    memory.py      historique court en RAM
  main.py          FastAPI (routes, CORS, service du front React)
  tests/           pytest
```
