from fastapi import Depends
from langchain_chroma import Chroma
from typing_extensions import Annotated

from app.shared.config.vectorstore import get_vectorstore

from .loader import index


class RagService:
    def __init__(self, vectorstore: Chroma):
        self.vectorstore = vectorstore

    def ingest(self) -> int:
        return index(self.vectorstore)

    def search(self, query: str, k: int = 4):
        return self.vectorstore.similarity_search_with_relevance_scores(
            query, k=k
        )


def get_rag_service(
    vectorstore: Annotated[Chroma, Depends(get_vectorstore)],
) -> RagService:
    return RagService(vectorstore)


RagServiceDep = Annotated[RagService, Depends(get_rag_service)]
