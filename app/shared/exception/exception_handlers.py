from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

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
