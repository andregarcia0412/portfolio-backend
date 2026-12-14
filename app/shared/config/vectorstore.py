from functools import lru_cache

import chromadb
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.shared.config.settings import get_settings

settings = get_settings()


@lru_cache
def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    return GoogleGenerativeAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        api_key=settings.GOOGLE_API_KEY,
    )


@lru_cache
def get_vectorstore() -> Chroma:
    kwargs = {
        "collection_name": "base",
        "embedding_function": get_embeddings(),
        "collection_metadata": {"hnsw:space": "cosine"},
    }

    if settings.CHROMA_RUN_MODE == "client":
        client = chromadb.HttpClient(
            host=settings.CHROMA_HOST, port=settings.CHROMA_PORT
        )
        return Chroma(client=client, **kwargs)

    return Chroma(persist_directory=settings.CHROMA_DIR, **kwargs)
