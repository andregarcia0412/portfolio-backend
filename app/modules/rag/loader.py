import time
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import (
    Language,
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

from app.shared.config.settings import get_settings

settings = get_settings()
BATCH_SIZE = 90

HEADERS = [("#", "h1"), ("##", "h2"), ("###", "h3")]

_header_splitter = MarkdownHeaderTextSplitter(HEADERS, strip_headers=False)
_splitter = RecursiveCharacterTextSplitter.from_language(
    Language.MARKDOWN, chunk_size=2000, chunk_overlap=200
)


def _load_docs() -> list[Document]:
    documents = []

    for md in Path(settings.BASE_FOLDER).rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        for document in _header_splitter.split_text(text):
            document.metadata["source"] = str(md)
            documents.append(document)
    return documents


def _chunkerize(documents: list[Document]) -> list[Document]:
    chunks = _splitter.split_documents(documents)
    for chunk in chunks:
        path = " > ".join(
            chunk.metadata[h]
            for h in ("h1", "h2", "h3")
            if h in chunk.metadata
        )
        if path:
            chunk.page_content = f"{path}\n\n{chunk.page_content}"
    return chunks


def index(vectorstore: Chroma) -> int:
    chunks = _chunkerize(_load_docs())
    if not chunks:
        raise ValueError(f"No .md files found in {settings.BASE_FOLDER}")

    vectorstore.reset_collection()
    for i in range(0, len(chunks), BATCH_SIZE):
        vectorstore.add_documents(chunks[i : i + BATCH_SIZE])
        if i + BATCH_SIZE < len(chunks):
            time.sleep(60)

    return len(chunks)
