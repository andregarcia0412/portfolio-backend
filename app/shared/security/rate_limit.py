from slowapi import Limiter
from slowapi.util import get_remote_address

from app.shared.config.settings import get_settings

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=get_settings().REDIS_URL,
    strategy="moving-window",
    headers_enabled=True,
)
