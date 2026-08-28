from fastapi import APIRouter
from app.api.chat import router as chat_router
from app.api.floats import router as floats_router
from app.api.ingest import router as ingest_router
from app.api.mcp import router as mcp_router
from app.api.profiles import router as profiles_router

api_router = APIRouter(prefix="/api")
api_router.include_router(floats_router)
api_router.include_router(profiles_router)
api_router.include_router(chat_router)
api_router.include_router(ingest_router)
api_router.include_router(mcp_router)
