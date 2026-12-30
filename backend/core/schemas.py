"""Schémas du domaine."""
from typing import List, Optional
from pydantic import BaseModel, Field


class ChatInput(BaseModel):
    message: str = Field(default="")
    name: str = Field(default="")
    age: int = Field(default=0)


class ChatOutput(BaseModel):
    response: str
    verdict: Optional[str] = None            # "VRAI" | "FAUX" | "À VÉRIFIER" | None
    confidence: Optional[float] = None
    lang: str = "fr"
    suggestions: List[str] = Field(default_factory=list)


class Health(BaseModel):
    status: str
    service: str = "DinoBot Fact-Check API"
    llm: str = "unknown"
    tts: str = "off"


class TTSInput(BaseModel):
    text: str


class ParentChild(BaseModel):
    child: str
    messages: int
    last_seen: Optional[str] = None


class ParentSummary(BaseModel):
    children: List[ParentChild] = Field(default_factory=list)
