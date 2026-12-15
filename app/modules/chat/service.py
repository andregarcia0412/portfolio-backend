import logging
import uuid
from typing import Annotated

from fastapi import Depends
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, trim_messages

from app.modules.rag.service import RagService, RagServiceDep
from app.shared.config.llm import get_llm
from app.shared.exception.exceptions import ServiceUnavailableError

from .constants.prompt import PROMPT
from .history import RedisHistoryStore, RedisHistoryStoreDep
from .schema import ChatRequest, ChatResponse

MAX_HISTORY_MESSAGES = 10

logger = logging.getLogger(__name__)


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
        history = self.histories.get(session_id)

        past = trim_messages(
            history.messages,
            max_tokens=MAX_HISTORY_MESSAGES,
            token_counter=len,
            strategy="last",
            start_on="human",
        )

        last_question = next(
            (
                message.content
                for message in reversed(past)
                if isinstance(message, HumanMessage)
            ),
            "",
        )
        results = self.rag_service.search(
            f"{last_question}\n{data.question}".strip(), k=6
        )

        knowledge_base = (
            "\n\n".join(
                f'<excerpt project="{r.metadata.h1 or "unknown"}">\n{r.content}\n</excerpt>'
                for r in results
            )
            or "(no relevant excerpts)"
        )

        prompt = PROMPT.invoke(
            {
                "question": data.question,
                "knowledge_base": knowledge_base,
                "history": past,
            }
        )
        try:
            answer = self.llm.invoke(prompt).text
        except Exception as e:
            logger.exception("LLM invocation failed")
            raise ServiceUnavailableError(
                "The assistant is temporarily unavailable"
            ) from e

        history.add_messages([HumanMessage(data.question), AIMessage(answer)])
        return ChatResponse(answer=answer, session_id=session_id)


def get_chat_service(
    rag_service: RagServiceDep,
    llm: Annotated[BaseChatModel, Depends(get_llm)],
    histories: RedisHistoryStoreDep,
) -> ChatService:
    return ChatService(rag_service, llm, histories)


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]
