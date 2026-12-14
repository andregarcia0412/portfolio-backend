from functools import lru_cache
from typing import Annotated

from fastapi.params import Depends
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_redis import RedisChatMessageHistory
from redis import Redis

from app.shared.config.settings import get_settings

settings = get_settings()


class RedisHistoryStore:
    def __init__(self, client: Redis, ttl: int = 3600):
        self.client = client
        self.ttl = ttl

    def get(self, session_id: str) -> BaseChatMessageHistory:
        return RedisChatMessageHistory(
            session_id=session_id, redis_client=self.client, ttl=self.ttl
        )


@lru_cache
def get_history_store() -> RedisHistoryStore:
    return RedisHistoryStore(Redis.from_url(settings.REDIS_URL))


RedisHistoryStoreDep = Annotated[RedisHistoryStore, Depends(get_history_store)]
