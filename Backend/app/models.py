from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class Message(BaseModel):
    role: str  # "user" ou "assistant"
    content: str
    timestamp: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[Message]] = []
    session_id: Optional[str] = "default"

class PropertyFilter(BaseModel):
    ville: Optional[str] = None
    type_bien: Optional[str] = None
    transaction: Optional[str] = None  # "vente" ou "location"
    prix_min: Optional[float] = None
    prix_max: Optional[float] = None
    surface_min: Optional[float] = None
    chambres_min: Optional[int] = None

class ChatResponse(BaseModel):
    response: str
    properties_found: Optional[List[Dict[str, Any]]] = []
    suggested_filters: Optional[Dict[str, Any]] = None
    session_id: str