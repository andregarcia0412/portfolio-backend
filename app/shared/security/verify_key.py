from hmac import compare_digest

from fastapi import Depends, Security
from fastapi.security import APIKeyHeader

from app.shared.config.settings import Settings, get_settings
from app.shared.exception.exceptions import UnauthorizedError

api_key_header = APIKeyHeader(name="X-API-PASSWORD", auto_error=False)


def verify_api_key(
    key: str = Security(api_key_header),
    settings: Settings = Depends(get_settings),
) -> None:
    if not key or not compare_digest(key, settings.INTERNAL_API_KEY):
        raise UnauthorizedError("Invalid API key")
