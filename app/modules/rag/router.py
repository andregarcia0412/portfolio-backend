from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.modules.rag.service import RagServiceDep
from app.shared.security.verify_key import verify_api_key

from .schema import IngestResponse, SearchResponse

router = APIRouter(
    prefix="/rag",
    tags=["rag"],
    dependencies=[Depends(verify_api_key)],
)


@router.post(
    "/ingest",
    response_model=IngestResponse,
    status_code=status.HTTP_201_CREATED,
)
def ingest(service: RagServiceDep):
    return service.ingest()


@router.get(
    "/search",
    response_model=list[SearchResponse],
    status_code=status.HTTP_200_OK,
)
def search(
    query: Annotated[str, Query(min_length=1, max_length=1000)],
    k: Annotated[int, Query(ge=1, le=5)],
    service: RagServiceDep,
):
    return service.search(query, k)
