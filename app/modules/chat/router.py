from fastapi import APIRouter, status

from app.modules.chat.schema import ChatRequest, ChatResponse

from .service import ChatServiceDep

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse, status_code=status.HTTP_200_OK)
def chat(data: ChatRequest, service: ChatServiceDep):
    return service.chat(data)
