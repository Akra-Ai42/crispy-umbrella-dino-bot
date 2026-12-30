"""Dino — API FastAPI (architecture hexagonale, v2).

Routes :
  POST /api/chat          {message,name,age} -> {response, verdict, confidence, lang, suggestions}
  POST /api/chat/stream   idem, en flux SSE (effet 'typing')
  POST /api/tts           {text} -> audio/mpeg (voix de Dino)
  GET  /api/parent/summary                 -> activité anonymisée (prénoms hachés)
  GET  /api/health (+ /health)
  GET  /{path}            -> sert le build React en prod
"""
import logging
import time
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse, Response
from fastapi.staticfiles import StaticFiles

from .config import get_settings
from .core.schemas import ChatInput, ChatOutput, Health, TTSInput, ParentSummary
from .core.service import DinoService
from .adapters.llm import OpenRouterLLM
from .adapters.memory import InMemoryHistory, SqliteHistory
from .adapters.tts import TTSClient

load_dotenv()
logging.basicConfig(level=logging.INFO)
settings = get_settings()

history = (SqliteHistory(settings.sqlite_path, settings.history_size, settings.retention_days)
           if settings.history_backend == "sqlite" else InMemoryHistory(settings.history_size))
service = DinoService(OpenRouterLLM(settings), history, settings.suggestions, settings.default_lang)
tts = TTSClient(settings)

app = FastAPI(title="DinoBot Fact-Check API", version="2.0.0")
app.add_middleware(
    CORSMiddleware, allow_origins=list(settings.allowed_origins), allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["*"],
)

# --- anti-abus : rate limiting en mémoire (par IP) ---
_RL: dict = {}


def rate_limit(request: Request):
    ip = request.client.host if request.client else "?"
    now = time.time()
    q = _RL.setdefault(ip, [])
    while q and q[0] < now - settings.rate_window:
        q.pop(0)
    if len(q) >= settings.rate_limit:
        raise HTTPException(status_code=429, detail="Trop de requêtes, réessaie dans un instant.")
    q.append(now)


@app.post("/api/chat", response_model=ChatOutput)
async def chat_endpoint(req: ChatInput, _=Depends(rate_limit)):
    if not req.name:
        return ChatOutput(response="Salutations ! Je suis Dino. Quel est votre charmant prénom ?")
    if req.age <= 0:
        return ChatOutput(response=f"Enchanté {req.name} ! Pourriez-vous m'indiquer votre âge ?")
    return await service.chat(req.name, req.message, req.age)


@app.post("/api/chat/stream")
async def chat_stream(req: ChatInput, _=Depends(rate_limit)):
    async def sse():
        async for tok in service.stream(req.name, req.message, req.age):
            yield "data: " + tok.replace("\n", "\\n") + "\n\n"
        yield "data: [DONE]\n\n"
    return StreamingResponse(sse(), media_type="text/event-stream")


@app.post("/api/tts")
async def tts_endpoint(req: TTSInput, _=Depends(rate_limit)):
    if not settings.tts_ready:
        raise HTTPException(status_code=503, detail="Voix non configurée (TTS_API_KEY).")
    try:
        audio = await tts.speak(req.text)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return Response(content=audio, media_type="audio/mpeg")


@app.get("/api/parent/summary", response_model=ParentSummary)
def parent_summary():
    fn = getattr(history, "summary", None)
    return ParentSummary(children=fn() if fn else [])


@app.get("/api/health", response_model=Health)
@app.get("/health", response_model=Health)
def health_check():
    return Health(
        status="healthy",
        llm="ready" if settings.llm_ready else "no_key",
        tts="ready" if settings.tts_ready else "off",
    )


FRONTEND_BUILD = Path(__file__).resolve().parent.parent / "frontend" / "build"
if FRONTEND_BUILD.is_dir():
    app.mount("/static", StaticFiles(directory=FRONTEND_BUILD / "static"), name="static")

    @app.get("/{full_path:path}")
    async def serve_react(full_path: str):
        candidate = FRONTEND_BUILD / full_path
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_BUILD / "index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.port)
