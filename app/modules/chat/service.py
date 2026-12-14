import uuid
from typing import Annotated

from fastapi.params import Depends
from langchain_core.language_models import BaseChatModel

from app.modules.rag.service import RagService, RagServiceDep
from app.shared.config.llm import get_llm
from app.shared.config.settings import get_settings

from .constants.prompt import PROMPT
from .history import RedisHistoryStore, RedisHistoryStoreDep
from .schema import ChatRequest, ChatResponse

MAX_HISTORY_MESSAGES = 10

settings = get_settings()


class ChatService:
    def __init__(
        self,
        rag_service: RagService,
        llm: BaseChatModel,
        histories: RedisHistoryStore,
    ):
        self.rag_service = rag_service
        self.llm = llm
        self.histories = histories

    def chat(self, data: ChatRequest) -> ChatResponse:
        session_id = data.session_id or str(uuid.uuid4())
        results = self.rag_service.search(data.question, k=6)

        if not results:
            return ChatResponse(
                answer="Não encontrei informações sobre isso no portfólio.",
                session_id=session_id,
            )

        knowledge_base = "\n\n----\n\n".join(
            result.content for result in results
        )

        prompt = PROMPT.invoke(
            {"question": data.question, "knowledge_base": knowledge_base}
        )
        return ChatResponse(
            answer=self.llm.invoke(prompt).text, session_id=session_id
        )


def get_chat_service(
    rag_service: RagServiceDep,
    llm: Annotated[BaseChatModel, Depends(get_llm)],
    histories: RedisHistoryStoreDep,
) -> ChatService:
    return ChatService(rag_service, llm, histories)


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]
