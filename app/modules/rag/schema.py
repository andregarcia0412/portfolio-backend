from pydantic import BaseModel


class IngestResponse(BaseModel):
    chunks: int


class ChunkMetadata(BaseModel):
    source: str
    h1: str | None = None
    h2: str | None = None
    h3: str | None = None


class SearchResponse(BaseModel):
    content: str
    metadata: ChunkMetadata
    score: float
