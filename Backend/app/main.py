from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os

from .models import ChatRequest, ChatResponse, PropertyFilter
from .services.ai_service import ai_service
from .services.data_service import data_service

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Chatbot Immobilier démarré !")
    print(f"📊 {len(data_service.get_all_properties())} biens chargés")
    yield
    # Shutdown
    print("👋 Arrêt du serveur")

app = FastAPI(
    title="Real Estate AI Chatbot API",
    description="API pour chatbot immobilier intelligent avec RAG",
    version="1.0.0",
    lifespan=lifespan
)

# CORS pour React
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Real Estate AI Chatbot API",
        "status": "running",
        "properties_count": len(data_service.get_all_properties())
    }

@app.get("/properties")
async def get_properties(
    ville: str = None,
    type_bien: str = None,
    transaction: str = None,
    prix_min: float = None,
    prix_max: float = None,
    surface_min: float = None,
    chambres_min: int = None
):
    """Récupère les biens avec filtres optionnels"""
    properties = data_service.filter_properties(
        ville=ville,
        type_bien=type_bien,
        transaction=transaction,
        prix_min=prix_min,
        prix_max=prix_max,
        surface_min=surface_min,
        chambres_min=chambres_min
    )
    return {"count": len(properties), "properties": properties}

@app.get("/properties/{prop_id}")
async def get_property(prop_id: str):
    """Récupère un bien par son ID"""
    prop = data_service.get_property_by_id(prop_id)
    if not prop:
        raise HTTPException(status_code=404, detail="Bien non trouvé")
    return prop

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Endpoint principal du chatbot"""
    try:
        result = await ai_service.generate_response(
            message=request.message,
            conversation_history=[msg.model_dump() for msg in request.conversation_history],
            session_id=request.session_id
        )
        return ChatResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/agence")
async def get_agence_info():
    """Informations sur l'agence"""
    return data_service.get_agence_info()

@app.get("/stats")
async def get_stats():
    """Statistiques des prix"""
    return data_service.get_price_stats()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)