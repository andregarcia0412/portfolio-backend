from pydantic import BaseModel


class IngestResponse(BaseModel):
    chunks: int


class SearchResponse(BaseModel):
    content: str
    metadata: dict[str, str | int | float | bool]
    score: float
