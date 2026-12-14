import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.api import api_router
from app.modules.rag.loader import index
from app.shared.config.settings import get_settings
from app.shared.config.vectorstore import get_vectorstore

logger = logging.getLogger("uvicorn.error")

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(
        "%s API v%s running on port %s",
        app.title,
        app.version,
        settings.PORT,
    )
    logger.info(
        "API Docs at http://localhost:%s/docs",
        settings.PORT,
    )

    vectorstore = get_vectorstore()
    if vectorstore._collection.count() == 0:
        index(vectorstore)
    app.state.vectorstore = vectorstore

    yield
    logger.info("%s API killed", app.title)


app = FastAPI(
    title="Portfolio Backend",
    version=settings.APP_VERSION,
    docs_url="/docs",
    lifespan=lifespan,
)

app.include_router(api_router)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app", host="0.0.0.0", port=settings.PORT or 8080, reload=True
    )
