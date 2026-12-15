from fastapi import Depends
from langchain_chroma import Chroma
from typing_extensions import Annotated

from app.modules.rag.schema import IngestResponse, SearchResponse
from app.shared.config.vectorstore import get_vectorstore
from app.shared.exception.exceptions import BadRequestError

from .loader import index
from .schema import ChunkMetadata


class RagService:
    def __init__(self, vectorstore: Chroma):
        self.vectorstore = vectorstore

    def ingest(self) -> IngestResponse:
        try:
            return IngestResponse(chunks=index(self.vectorstore))
        except ValueError as e:
            raise BadRequestError(str(e))

    def search(self, query: str, k: int = 4):
        result = self.vectorstore.similarity_search_with_relevance_scores(
            query, k=k
        )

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
