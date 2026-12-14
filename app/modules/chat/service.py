from typing import Annotated

from fastapi.params import Depends
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate

from app.modules.rag.service import RagService, RagServiceDep
from app.shared.config.llm import get_llm
from app.shared.config.settings import get_settings

from .constants.prompt import prompt_template
from .schema import ChatRequest, ChatResponse

settings = get_settings()

PROMPT = ChatPromptTemplate.from_template(prompt_template)


class ChatService:
    def __init__(self, rag_service: RagService, llm: BaseChatModel):
        self.rag_service = rag_service
        self.llm = llm

    def chat(self, data: ChatRequest) -> ChatResponse:
        results = self.rag_service.search(data.question, k=6)

        if not results:
            return ChatResponse(
                answer="Não encontrei informações sobre isso no portfólio."
            )

        knowledge_base = "\n\n----\n\n".join(
            result.content for result in results
        )

        prompt = PROMPT.invoke(
            {"question": data.question, "knowledge_base": knowledge_base}
        )
        return ChatResponse(answer=self.llm.invoke(prompt).text)


def get_chat_service(
    rag_service: RagServiceDep, llm: Annotated[BaseChatModel, Depends(get_llm)]
) -> ChatService:
    return ChatService(rag_service, llm)


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]
