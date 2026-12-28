"""Schémas du domaine (contrat d'API inchangé)."""
from pydantic import BaseModel, Field


class ChatInput(BaseModel):
    message: str = Field(default="", description="Message de l'utilisateur")
    name: str = Field(default="", description="Prénom de l'enfant")
    age: int = Field(default=0, description="Âge de l'enfant")


class ChatOutput(BaseModel):
    response: str


class Health(BaseModel):
    status: str
    service: str = "DinoBot Fact-Check API"
    llm: str = "unknown"
