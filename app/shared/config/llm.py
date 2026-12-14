from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI

from app.shared.config.settings import get_settings

settings = get_settings()


@lru_cache
def get_llm() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=settings.CHAT_MODEL, api_key=settings.GOOGLE_API_KEY
    )
