from fastapi import APIRouter, Request, Response, status

from app.modules.chat.schema import ChatRequest, ChatResponse
from app.shared.security.rate_limit import limiter

from .service import ChatServiceDep

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse, status_code=status.HTTP_200_OK)
@limiter.limit("5/minute;50/day")
def chat(
    request: Request,
    response: Response,
    data: ChatRequest,
    service: ChatServiceDep,
):
    return service.chat(data)
