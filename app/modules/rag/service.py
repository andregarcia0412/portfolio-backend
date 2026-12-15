import logging

from fastapi import Depends
from langchain_chroma import Chroma
from typing_extensions import Annotated

from app.modules.rag.schema import IngestResponse, SearchResponse
from app.shared.config.vectorstore import get_vectorstore
from app.shared.exception.exceptions import (
    BadRequestError,
    ServiceUnavailableError,
)

from .loader import index
from .schema import ChunkMetadata

logger = logging.getLogger(__name__)


class RagService:
    def __init__(self, vectorstore: Chroma):
        self.vectorstore = vectorstore

    def ingest(self) -> IngestResponse:
        try:
            logger.info("RAG: indexing vector store")
            total = index(self.vectorstore)
            logger.info("RAG: %s chunks indexed", total)
            return IngestResponse(chunks=total)
        except ValueError as e:
            raise BadRequestError(str(e))

    def search(self, query: str, k: int = 4):
        try:
            result = self.vectorstore.similarity_search_with_relevance_scores(
                query, k=k
            )
        except Exception as e:
            logger.exception("Vector search failed")
            raise ServiceUnavailableError(
                "Search is temporarily unavailable"
            ) from e

        return [
            SearchResponse(
                content=doc.page_content,
                metadata=ChunkMetadata.model_validate(doc.metadata),
                score=score,
            )
            for doc, score in result
        ]


def get_rag_service(
    vectorstore: Annotated[Chroma, Depends(get_vectorstore)],
) -> RagService:
    return RagService(vectorstore)


RagServiceDep = Annotated[RagService, Depends(get_rag_service)]
