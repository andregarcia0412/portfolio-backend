from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel


class HealthOut(BaseModel):
    status: Literal["ok"] = "ok"


api_router = APIRouter(prefix="/api/v1")


@api_router.get("/health", response_model=HealthOut, tags=["Health Check"])
def health():
    return {"status": "ok"}
