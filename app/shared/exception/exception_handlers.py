from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded

from app.shared.exception.exceptions import AppError


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, e: AppError):
        return JSONResponse(
            status_code=e.status_code,
            content={
                "status_code": e.status_code,
                "code": e.code,
                "message": e.message,
            },
        )

    @app.exception_handler(RateLimitExceeded)
    async def handle_rate_limit(request: Request, e: RateLimitExceeded):
        response = JSONResponse(
            status_code=429,
            content={
                "status_code": 429,
                "code": "too_many_requests",
                "message": f"Rate limit exceeded: {e.detail}",
            },
        )
        return request.app.state.limiter._inject_headers(
            response, request.state.view_rate_limit
        )
