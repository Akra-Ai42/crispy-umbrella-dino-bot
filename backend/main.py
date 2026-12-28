"""Dino Bot — API FastAPI (architecture hexagonale).

Contrat d'API strictement inchangé par rapport à la version POC :
  POST /api/chat   {message, name, age}  ->  {response}
  GET  /api/health                       ->  {status, service, llm}
  GET  /{path}     (catch-all)           ->  sert le build React en prod
"""
import logging
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import get_settings
from .core.schemas import ChatInput, ChatOutput, Health
from .core.service import DinoService
from .adapters.llm import TogetherLLM
from .adapters.memory import InMemoryHistory

load_dotenv()
logging.basicConfig(level=logging.INFO)

settings = get_settings()
# Câblage hexagonal : le domaine reçoit ses adaptateurs (LLM + mémoire).
service = DinoService(llm=TogetherLLM(settings), history=InMemoryHistory(settings.history_size))

app = FastAPI(title="DinoBot Fact-Check API", version="1.0.0")

# CORS en liste blanche (plus de allow_origins=["*"]).
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.allowed_origins),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.post("/api/chat", response_model=ChatOutput)
async def chat_endpoint(req: ChatInput):
    if not req.name:
        return ChatOutput(response="Salutations ! Je suis Dino Bot. Quel est votre charmant prénom ?")
    if req.age <= 0:
        return ChatOutput(response=f"Enchanté {req.name} ! Pourriez-vous m'indiquer votre âge ?")
    reply = await service.chat(req.name.lower(), req.message, req.name, req.age)
    return ChatOutput(response=reply)


@app.get("/api/health", response_model=Health)
@app.get("/health", response_model=Health)
def health_check():
    return Health(status="healthy", llm="ready" if settings.llm_ready else "no_token")


# --- Service du frontend React en production ---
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
