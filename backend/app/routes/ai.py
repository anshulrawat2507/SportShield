from fastapi import APIRouter

from ..services import ai_engine, gemini_service

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/status")
def ai_status():
    return ai_engine.get_ai_model_status()


@router.get("/gemini-status")
def gemini_status():
    return gemini_service.get_gemini_status()
