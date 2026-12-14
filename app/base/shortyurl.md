# ShortyURL

## Quick facts

- **What it is:** a full-stack URL shortener. You paste a long URL and get a short link with an eight-character code.
- **Author:** André Paiva Garcia — personal project, developed solo.
- **Started:** September 2026.
- **Main technologies:** NestJS 12, TypeScript 6, MongoDB 7, Mongoose 9, Joi, class-validator, @nestjs/throttler, Swagger, Jest, React 19 (with React Compiler), Vite 8, Tailwind CSS 4, Axios, Zod 4, Docker Compose.
- **Live site:** https://www.shortyurl.com.br/
- **Repository:** https://github.com/andregarcia0412/url-shortener

## Summary

ShortyURL works like bit.ly: the user pastes a long URL, clicks to shorten it, and receives a short link such as `https://www.shortyurl.com.br/aB3xK9pQ` that can be copied. Anyone who opens the short link is redirected to the original URL, and the system counts how many times each link was clicked.

The backend is a REST API built with **NestJS** and organised in layers (controller → service → use case → repository) with **ports and adapters**, persisting data in **MongoDB**. The frontend is a single-screen **React 19 + Vite + Tailwind CSS 4** app: paste, shorten, copy.

## Features

| Feature | Description |
|---|---|
| Link shortening | `POST /api/v1/link` generates a unique 8-character code |
| Redirection | `GET /:shortCode` responds with HTTP 302 to the original URL |
| Click counter | Each redirect increments `clickAmount` atomically |
| Link lookup | `GET /api/v1/link/:shortCode` returns the link's data without redirecting and without counting a click |
| Rate limiting | A global limit plus a stricter limit of 10 requests per minute on link creation |
| Validation on both sides | class-validator on the server and Zod on the client |
| Live documentation | Swagger UI at `/api/v1/docs` |
| SEO aware | `X-Robots-Tag: noindex, nofollow` on redirects plus a `robots.txt` |
| Custom design system | Colour tokens in Tailwind 4's `@theme`, dark theme |
| Accessibility | Semantic HTML, alt text on icons, error messages announced to screen readers, and a `<noscript>` fallback |

## How it works

### Request flow

```
Browser (React)
  │  POST /api/v1/link { originalUrl }
  ▼
LinkController → LinkService → CreateLinkUseCase → LinkRepository → MongoDB
                                 random 8-char code      unique index
                                 retry on collision
  ▲
  │  201 { originalUrl, shortCode (full short URL), clickAmount, timestamps }

Anyone
  │  GET /aB3xK9pQ
  ▼
LinkRedirectController → ResolveLinkUrlUseCase → findOneAndUpdate($inc clickAmount)
  │  302 → original URL
```

### Short code generation

- Codes have **8 characters** from an alphabet of 62 (a–z, A–Z, 0–9), which gives about **2.18 × 10¹⁴** possible codes.
- Codes are **random**, not sequential, so links cannot be guessed or enumerated (with a counter, `aB3` would reveal that `aB4` exists).
- They are generated with Node's `crypto.randomInt`, a cryptographically secure random generator that does not favour some characters over others.
- The code does not check whether a code is free before saving. It tries to insert the link directly, and a **unique index** in MongoDB guarantees uniqueness. If a duplicate-key error happens, a new code is generated and the insert is retried, up to 5 attempts. This is safe even when two requests arrive at the same time, which a "check, then insert" approach is not.

### Redirection and click counting

- All API routes live under `/api/v1`, but short links must be short, so the redirect route is the only one excluded from that prefix and lives at the root of the domain.
- The lookup, the existence check and the click increment happen in **one atomic MongoDB operation** (`findOneAndUpdate` with `$inc`), so no click is lost when many people open the same link at the same time.
- The redirect uses **HTTP 302 (temporary)** rather than 301 (permanent). Browsers cache 301 redirects, so after the first visit they would go straight to the destination and the click would never be counted.
- Malformed codes and codes that do not exist both return **404**, so the API does not reveal the code format.

### SEO controls

- Redirect responses carry the header `X-Robots-Tag: noindex, nofollow`, so search engines do not index short links.
- `robots.txt` blocks crawling of `/api/` but intentionally allows the short links to be crawled, because a crawler that is blocked never sees the `noindex` header.

### Validation in three layers

- A global NestJS `ValidationPipe` that **rejects** any unknown field in the request body (protection against mass assignment).
- The create DTO only accepts absolute `http` or `https` URLs, so things like `javascript:` links never reach the database.
- A custom pipe validates the short code with the regex `^[A-Za-z0-9]{8}$`.
- The frontend validates the URL again with Zod to give the user instant feedback.

### Rate limiting

A global, configurable request limit applies to every route, and link creation, the only endpoint that writes data, has a stricter limit of **10 requests per minute**.

### Architecture

- The `link` module uses **ports and adapters**: controllers and use cases depend on interfaces (`LinkServicePort`, `LinkRepositoryPort`) registered as NestJS providers through a `Symbol`. Replacing Mongoose with another database adapter would not touch anything above the repository.
- Use cases: create link, find link and resolve URL.
- The response DTO adds the configured `BASE_URL`, so the client receives a ready-to-use short URL.

### Configuration and infrastructure

- All environment variables are validated at startup with a **Joi** schema; the app does not boot if something is missing or malformed. Allowed CORS origins are optional in development and **required in production**.
- The MongoDB connection string is composed from individual variables (user, password, host, port, database), and the same values feed Docker Compose, so the app and the container cannot drift apart.
- Docker Compose runs **MongoDB 7** (with a health check and a named volume) and **Mongo Express** as a development admin UI.

### Frontend

- One screen: an input form that, after a successful request, is replaced by a result card with the short link and a copy action, and a button to shorten another link.
- Zod validation, an Axios API client, and types that mirror the backend DTOs.
- Design tokens (background, surface, text, accent colours) defined in Tailwind CSS 4's `@theme` block, with no `tailwind.config.js`.
- The React Compiler handles memoisation automatically.
- Full metadata: description, canonical URL, theme colour, Open Graph and Twitter card tags.

## API

- `POST /api/v1/link` — body `{ "originalUrl": "https://example.com/..." }`, returns `201` with the link data and the full short URL.
- `GET /api/v1/link/:shortCode` — returns the link data without redirecting or counting a click.
- `GET /:shortCode` — redirects with `302` and increments the click counter.

## Running locally

Requires Node.js 20+ and Docker. In `backend/`: copy `.env.example` to `.env`, run `npm install`, `docker compose up -d` (MongoDB on 27017 and Mongo Express on 8081) and `npm run start:dev` (API on port 3000, Swagger at `/api/v1/docs`). In `frontend/`: copy `.env.example`, run `npm install` and `npm run dev` (port 5173). Backend tests run with Jest (`npm run test`) and linting with oxlint.

## Skills demonstrated

NestJS REST API design, hexagonal architecture, MongoDB and Mongoose (unique indexes, atomic updates), secure random code generation, concurrency-safe inserts, HTTP redirect semantics and SEO, input validation, rate limiting, configuration validation, Docker Compose, React 19 with Tailwind CSS 4, accessibility, and deploying a full-stack app on a custom domain.

## Links

- Live site: https://www.shortyurl.com.br/
- Repository: https://github.com/andregarcia0412/url-shortener
