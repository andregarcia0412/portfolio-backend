from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from app.modules.chat.router import router as chat_router
from app.modules.rag.router import router as rag_router


class HealthOut(BaseModel):
    status: Literal["ok"] = "ok"


api_router = APIRouter(prefix="/api/v1")


@api_router.get("/health", response_model=HealthOut, tags=["Health Check"])
def health():
    return {"status": "ok"}


api_router.include_router(rag_router)
api_router.include_router(chat_router)
