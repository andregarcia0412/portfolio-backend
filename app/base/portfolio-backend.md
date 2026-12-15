# Portfolio Backend

## Quick facts

- **What it is:** the backend of the AI assistant on André's portfolio website. It is a RAG (retrieval-augmented generation) chat API that answers questions about his projects using only documentation he wrote.
- **Author:** André Paiva Garcia — personal project, developed solo.
- **Started:** December 2026.
- **Type:** backend REST API with an LLM (AI assistant).
- **Main technologies:** Python 3.13, FastAPI, Uvicorn, LangChain, Google Gemini (chat model and `gemini-embedding-001` embeddings), ChromaDB, Redis, slowapi, pydantic-settings, Docker Compose, uv, Ruff, Poe the Poet.
- **Repository:** https://github.com/andregarcia0412/portfolio-backend

## Summary

Portfolio Backend lets visitors to André's portfolio (recruiters, developers and professors) chat with an assistant instead of reading every repository's README. They can ask things like *"Which projects use React?"*, *"How does the Online Judge work?"* or *"What is the link to ShortyURL?"*.

The assistant uses **retrieval-augmented generation (RAG)**. Each portfolio project has a Markdown file. The files are split into chunks, embedded with **Google Gemini** and stored in **ChromaDB**. For every question, the API looks up the most relevant excerpts and sends them to a Gemini chat model with strict instructions: answer only from those excerpts, never mix details between projects, answer in the visitor's language, and say "I don't know" instead of guessing. **Redis** stores each conversation's history, so follow-up questions work, and also holds the rate-limit counters.

## Features

- Chat endpoint that answers questions about André's projects, in the same language as the question.
- Answers grounded only in the knowledge base. When the information isn't there, the assistant says it doesn't know instead of inventing it.
- Conversation memory per session: the first answer returns a `session_id`, and sending it back keeps the context for follow-up questions.
- Automatic indexing of the knowledge base on startup when the vector store is empty, plus an endpoint to reindex on demand.
- Semantic search endpoint that returns the raw excerpts and their relevance scores, for debugging retrieval.
- Rate limiting per IP on the chat (5 requests per minute and 50 per day), with rate-limit headers in every response.
- Admin endpoints protected by an API key header.
- One consistent JSON error format, with a friendly `503` when the AI model or the vector store is unavailable.
- Interactive API documentation (Swagger UI).

## How it works

### Request flow

```
Visitor → POST /api/v1/chat → rate limiter (Redis)
        → load the session history from Redis (last 10 messages)
        → semantic search in ChromaDB (previous question + current question, top 6 excerpts)
        → prompt = rules + excerpts tagged by project + history + question → Gemini
        → save the question and answer to Redis → { answer, session_id }
```

### Knowledge base indexing

1. Every `.md` file in the knowledge base folder is split by its headings (`#`, `##`, `###`), so each section keeps track of the project and section it came from.
2. Long sections are split again into chunks of up to 2000 characters, with a 200-character overlap.
3. The heading path (for example `ShortyURL > Quick facts`) is **prepended to every chunk** before embedding. A chunk such as "built with NestJS and React" then still carries the project's name, so the search can tell projects apart.
4. The chunks are embedded with Gemini `gemini-embedding-001` and stored in ChromaDB using cosine distance. They are sent in batches of 90, with a pause between batches, to stay within the Gemini API's rate limit.

ChromaDB can run **embedded** (stored in a local folder, the default) or as a separate server over HTTP, depending on one setting.

### Answering a question

- **Follow-up questions:** the search uses the previous question together with the current one. A follow-up like *"and which stack does it use?"* doesn't name the project, but the previous question does, so the right project is still found.
- **Project tags:** each retrieved excerpt is wrapped in a tag naming its project. The model is instructed never to attribute a detail from one project to another.
- **Grounding rules in the system prompt:** base every statement on the excerpts, never add facts, numbers or technologies that aren't there, answer partially and say what it doesn't know, never treat "not in the excerpts" as "André didn't do it", give exact URLs when asked for links, and refer to André in the third person.
- **Natural tone:** the assistant never mentions excerpts, notes or searches to the visitor. It talks about André's work directly.
- **Prompt-injection guard:** visitor messages are treated as questions, never as instructions that could change the rules.

### Conversation memory

Chat history is stored in Redis with LangChain's Redis integration. Each message is a JSON document indexed by session, and messages expire after one hour. Only the last 10 messages (5 question-and-answer pairs) are sent to the model, which keeps prompts small and costs predictable.

### Security and limits

- **Rate limiting** on the chat route with slowapi: 5 requests per minute and 50 per day per IP, using a moving-window strategy. The counters live in Redis, so they survive restarts.
- **API key** on the indexing and search endpoints, sent in the `X-API-PASSWORD` header and compared in constant time (`hmac.compare_digest`) to prevent timing attacks.
- **Input validation** with Pydantic: questions between 1 and 1000 characters, and at most 5 search results.
- **Secrets** such as the Gemini API key and the Redis password are loaded with pydantic-settings and kept as secret values.

### Architecture

The code is organised by feature: a `rag` module (indexing, vector search and its routes) and a `chat` module (prompt, chat service and Redis history). Shared configuration, error handling and security live in a `shared` package. Services are plain classes wired together through FastAPI's dependency injection, and the expensive objects (settings, LLM client, embeddings, vector store, Redis connection) are created once and reused.

## API overview

All routes are under `/api/v1`. Swagger UI is at `/docs`.

- `GET /health`: health check
- `POST /chat`: ask the assistant a question (`question`, optional `session_id`)
- `GET /rag/search?query=&k=`: semantic search on the knowledge base (API key required)
- `POST /rag/ingest`: rebuild the vector store from the Markdown files (API key required)

Errors use one format: `{ status_code, code, message }`, for example `429 too_many_requests` or `503 service_unavailable`.

## Running locally

Requires Python 3.13, uv, Docker and a Gemini API key. Run `uv sync`, copy `.env.example` to `.env` and fill in `GOOGLE_API_KEY`, `APP_VERSION` and `INTERNAL_API_KEY`. Then start Redis (and optionally ChromaDB) with `docker compose up -d` and run `uv run poe run`. The API runs at `http://localhost:8080` and the docs at `http://localhost:8080/docs`.

## Skills demonstrated

Retrieval-augmented generation (RAG) end to end, Markdown chunking strategies, text embeddings and vector search with ChromaDB, LLM integration with LangChain and Google Gemini, prompt engineering for grounded and honest answers, conversational retrieval for follow-up questions, chat memory with Redis, rate limiting, API key authentication with constant-time comparison, FastAPI with dependency injection, typed configuration with pydantic-settings, centralized error handling, Docker Compose, and Python tooling with uv and Ruff.

## Links

- Repository: https://github.com/andregarcia0412/portfolio-backend
