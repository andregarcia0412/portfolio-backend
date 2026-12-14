from functools import lru_cache

from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.shared.config.settings import get_settings

settings = get_settings()


@lru_cache
def get_vectorstore() -> Chroma:
    return Chroma(
        collection_name="base",
        embedding_function=GoogleGenerativeAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            api_key=settings.GOOGLE_API_KEY,
        ),
        persist_directory=settings.CHROMA_DIR,
    )
