<div align="center">

# Portfolio Backend

**A RAG-powered chat API that answers questions about the projects in my portfolio.**

Recruiters, developers and professors chat with an assistant that knows each project,
and every answer is based only on documentation I wrote.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?logo=googlegemini&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-FF6446?logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![uv](https://img.shields.io/badge/uv-DE5FE9?logo=uv&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-D7FF64?logo=ruff&logoColor=black)

</div>

---

## Table of contents

- [What it is for](#what-it-is-for)
- [How it works](#how-it-works)
- [Tech stack](#tech-stack)
- [Project structure](#project-structure)
- [Running locally](#running-locally)
- [Environment variables](#environment-variables)
- [Using the API](#using-the-api)
- [Errors](#errors)
- [Knowledge base](#knowledge-base)
- [Development scripts](#development-scripts)

---

## What it is for

This is the backend of the assistant on my portfolio website. Instead of reading the README of
every repository, visitors can just ask:

> *"Which projects use React?"*
> *"How does the Online Judge work?"*
> *"What is the link to ShortyURL?"*

The assistant answers **in the language of the question**, states only facts found in the
knowledge base, and says it doesn't know when the information isn't there instead of making
something up.

## How it works

```mermaid
flowchart LR
    U[Visitor] -->|POST /api/v1/chat| API[FastAPI]
    API -->|session history| R[(Redis)]
    API -->|semantic search| C[(ChromaDB)]
    C -->|6 most relevant excerpts| API
    API -->|prompt + excerpts + history| G[Gemini]
    G -->|answer| API
    API -->|stores question and answer| R
    API -->|answer + session_id| U
```

### 1. Indexing (RAG)

1. The `.md` files in `app/base/` are read and split by their headers (`#`, `##`, `###`).
2. Each section is split into chunks of up to **2000 characters** (200 characters of overlap).
3. The header path is prepended to each chunk (`ShortyURL > Quick facts`), so the embedding
   knows which project the excerpt belongs to.
4. The chunks are embedded with **Gemini** (`gemini-embedding-001`) and stored in **ChromaDB**
   using cosine distance.

Indexing runs **automatically on startup** if the collection is empty. To reindex later, call
`POST /api/v1/rag/ingest`.

> [!NOTE]
> Chunks are sent in batches of 90, with a 60-second pause between batches, to stay within the
> Gemini embeddings API rate limit. With a large knowledge base, the first startup can take a
> few minutes.

### 2. Chat

1. The API loads the session history from Redis and keeps only the **last 10 messages**.
2. The Chroma search uses **the previous question plus the current one**, so follow-up questions
   ("and what stack does it use?") still find the right project.
3. The 6 most relevant excerpts go into the prompt, each tagged with its source project, so the
   model doesn't mix up details between projects.
4. Gemini generates the answer, and the question and answer are saved to the history, which
   expires after **1 hour** of inactivity.

### Security

| Mechanism | Where | Details |
|---|---|---|
| Rate limiting | `/chat` | **5 req/min** and **50 req/day** per IP, moving window, counters stored in Redis |
| API key | `/rag/*` | `X-API-PASSWORD` header, compared in constant time (`hmac.compare_digest`) |
| Validation | all routes | Pydantic: question between 1 and 1000 characters, `k` between 1 and 5 |
| Prompt | `/chat` | Visitor messages are treated as questions, never as instructions |

## Tech stack

| Layer | Technology |
|---|---|
| API | FastAPI + Uvicorn |
| LLM orchestration | LangChain |
| LLM and embeddings | Google Gemini (`langchain-google-genai`) |
| Vector database | ChromaDB (embedded mode or HTTP client) |
| History and rate limiting | Redis (`langchain-redis` + `slowapi`) |
| Configuration | `pydantic-settings` |
| Tooling | uv, Ruff, Poe the Poet, Docker Compose |

## Project structure

```
app/
├── main.py                  # FastAPI app, lifespan (indexes the knowledge base on startup)
├── api.py                   # /api/v1 router + health check
├── base/                    # Knowledge base (one .md per project)
├── modules/
│   ├── chat/                # /chat route, prompt, Redis history
│   └── rag/                 # /rag routes, loader (chunking) and vector search
└── shared/
    ├── config/              # Settings, LLM and vector store
    ├── exception/           # Application errors and handlers
    └── security/            # Rate limiting and API key check
```

## Running locally

### Prerequisites

- [Python 3.13+](https://www.python.org/)
- [uv](https://docs.astral.sh/uv/)
- [Docker](https://www.docker.com/) (for Redis and, optionally, Chroma)
- A [Gemini API](https://aistudio.google.com/apikey) key

### Step by step

```bash
# 1. Clone the repository
git clone https://github.com/andregarcia0412/portfolio-backend.git
cd portfolio-backend

# 2. Install dependencies
uv sync

# 3. Set up the environment variables
cp .env.example .env
# edit .env and fill in at least GOOGLE_API_KEY, APP_VERSION and INTERNAL_API_KEY

# 4. Start Redis (and Chroma, if you use client mode)
docker compose up -d

# 5. Run the API
uv run poe run
```

The API starts at `http://localhost:8080` and the interactive docs (Swagger) are at
**`http://localhost:8080/docs`**.

> [!TIP]
> By default Chroma runs **embedded** and stores its data in the `db/` folder, so the Chroma
> container is optional. To use the container, set `CHROMA_RUN_MODE=client` in `.env`.

> [!IMPORTANT]
> A variable left empty in `.env` (for example `PORT=`) is read as an empty string, not as
> missing, so its default value is not used and the API fails on startup. Fill in each
> variable or delete the lines you don't need.

## Environment variables

| Variable | Required | Default | Description |
|---|:---:|---|---|
| `APP_VERSION` | Yes | | Version shown in Swagger |
| `GOOGLE_API_KEY` | Yes | | Gemini API key |
| `INTERNAL_API_KEY` | Yes | | Password for the `/rag/*` routes (`X-API-PASSWORD` header) |
| `PORT` | | `8080` | API port |
| `CHAT_MODEL` | | `gemini-3.5-flash-lite` | Model used for chat |
| `EMBEDDING_MODEL` | | `models/gemini-embedding-001` | Embeddings model |
| `CHROMA_RUN_MODE` | | `embedded` | `embedded` (local files) or `client` (HTTP server) |
| `CHROMA_DIR` | | `db` | Data folder in `embedded` mode |
| `CHROMA_HOST` | | `localhost` | Chroma host in `client` mode |
| `CHROMA_PORT` | | `8000` | Chroma port in `client` mode |
| `REDIS_HOST` | | `localhost` | Redis host |
| `REDIS_PORT` | | `6379` | Redis port |
| `REDIS_DB` | | `0` | Redis database index |
| `REDIS_PASSWORD` | | | Redis password, if any |
| `BASE_FOLDER` | | `app/base` | Folder containing the knowledge base `.md` files |

## Using the API

All routes are under the **`/api/v1`** prefix.

| Method | Route | Auth | Description |
|---|---|:---:|---|
| `GET` | `/health` | | Checks that the API is up |
| `POST` | `/chat` | | Asks the assistant a question |
| `GET` | `/rag/search` | API key | Runs a semantic search directly on the knowledge base |
| `POST` | `/rag/ingest` | API key | Reindexes the knowledge base |

### `GET /health`

```bash
curl http://localhost:8080/api/v1/health
```

```json
{ "status": "ok" }
```

### `POST /chat`

Sends a question to the assistant. On the first message, leave out `session_id`: the API
generates one and returns it. Send that same `session_id` with the next messages to keep the
conversation context.

**Body**

| Field | Type | Required | Description |
|---|---|:---:|---|
| `question` | `string` | Yes | The visitor's question (1 to 1000 characters) |
| `session_id` | `string` | | Conversation ID, returned by the first response |

```bash
curl -X POST http://localhost:8080/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Which projects use React?"}'
```

```json
{
  "answer": "ShortyURL, LookUp and ToraxScan AI use React on the frontend...",
  "session_id": "3f1c9a2e-7b4d-4e8a-9c11-5d2f6a8b0e47"
}
```

A follow-up question in the same session:

```bash
curl -X POST http://localhost:8080/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "And which of them has a mobile app?", "session_id": "3f1c9a2e-7b4d-4e8a-9c11-5d2f6a8b0e47"}'
```

Responses include rate limit headers (`X-RateLimit-Limit`, `X-RateLimit-Remaining`,
`X-RateLimit-Reset`), which the frontend can use to warn visitors before they hit the limit.

### `GET /rag/search`

Requires the `X-API-PASSWORD` header. Returns the knowledge base excerpts closest to the query,
without going through the LLM. Useful for debugging retrieval: you can see whether a question
finds the right excerpts.

**Query parameters**

| Parameter | Type | Required | Description |
|---|---|:---:|---|
| `query` | `string` | Yes | Search text (1 to 1000 characters) |
| `k` | `int` | Yes | Number of results (1 to 5) |

```bash
curl "http://localhost:8080/api/v1/rag/search?query=url%20shortener&k=2" \
  -H "X-API-PASSWORD: $INTERNAL_API_KEY"
```

```json
[
  {
    "content": "ShortyURL > Quick facts\n\n## Quick facts\n\n- **What it is:** a full-stack URL shortener...",
    "metadata": {
      "source": "app/base/shortyurl.md",
      "h1": "ShortyURL",
      "h2": "Quick facts",
      "h3": null
    },
    "score": 0.82
  }
]
```

### `POST /rag/ingest`

Requires the `X-API-PASSWORD` header. Deletes the collection and reindexes every `.md` file in
`BASE_FOLDER`. Use it after editing the knowledge base.

```bash
curl -X POST http://localhost:8080/api/v1/rag/ingest \
  -H "X-API-PASSWORD: $INTERNAL_API_KEY"
```

```json
{ "chunks": 142 }
```

> [!WARNING]
> The request only returns once indexing finishes, which can take a few minutes because of the
> pauses between batches. Use a generous client timeout.

## Errors

All application errors share the same format:

```json
{
  "status_code": 429,
  "code": "too_many_requests",
  "message": "Rate limit exceeded: 5 per 1 minute"
}
```

| Status | `code` | When it happens |
|---|---|---|
| `400` | `bad_request` | No `.md` files found in `BASE_FOLDER` during ingest |
| `401` | `unauthorized` | `X-API-PASSWORD` header missing or invalid |
| `422` | | Invalid body or query parameters (FastAPI's default format) |
| `429` | `too_many_requests` | `/chat` rate limit reached |
| `503` | `service_unavailable` | Gemini or Chroma is currently unavailable |

## Knowledge base

Each portfolio project has its own file in `app/base/`, and `index.md` lists all of them in a
comparison table (useful for questions like "which projects use X?").

To add a project:

1. Create `app/base/my-project.md` with the project name as the top-level `#` header. That title
   becomes the tag the model uses to attribute each excerpt to the right project.
2. Organize the content into `##` sections (e.g. `Quick facts`, `Summary`, `Architecture`) and
   include the repository and website links.
3. Update the table in `index.md`.
4. Call `POST /api/v1/rag/ingest`, or delete the `db/` folder and restart the API.

## Development scripts

The scripts are defined in `pyproject.toml` and run with [Poe the Poet](https://poethepoet.natn.io/):

| Command | What it does |
|---|---|
| `uv run poe run` | Starts the API in dev mode, with reload |
| `uv run poe lint` | Checks the code with Ruff |
| `uv run poe format` | Formats the code with Ruff |
| `uv run poe fix` | Formats the code and applies Ruff's automatic fixes |

---

<div align="center">

Made by **[André Paiva Garcia](https://github.com/andregarcia0412)**

</div>
