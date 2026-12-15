# Platinado

## Quick facts

- **What it is:** a virtual game shelf. Users log the games they have played, are playing or plan to play, with a completion status, hours played, start and finish dates, a star rating and personal notes, on top of a shared game catalogue.
- **Author:** André Paiva Garcia — developed solo.
- **Context:** a study project built around design patterns (GoF and GRASP), as described in its README.
- **Started:** September 2026. The project is still in development.
- **Type:** full-stack web application (REST API + single-page application).
- **Main technologies:** Java 21, Spring Boot 4.1, Spring Security, Spring Data JPA (Hibernate), Flyway, MySQL 8, Redis 7, MinIO (S3-compatible storage, AWS SDK v2), JWT (auth0 java-jwt), springdoc OpenAPI + Swagger UI, Docker Compose. Frontend with Angular 22 (standalone components and signals), TypeScript, Reactive Forms and Tailwind CSS 4.
- **Repository:** https://github.com/andregarcia0412/platinado

## Summary

Platinado ("platinum'd", Brazilian gamer slang for earning a game's platinum trophy) gathers in one place the gaming history that is usually scattered across different platforms. It works both as a personal diary and as a showcase of the user's collection. Each user keeps a **shelf** of games. For each game they record a status (Queued, Playing, Finished, *Platinado* or Abandoned), the hours played, the dates they started and finished, a rating from half a star to five stars, and notes. Games come from a shared **catalogue** that administrators manage, with cover images, release dates and a game type (main game, DLC, expansion, remake, port and others). The interface is in Portuguese.

The backend is a **Spring Boot** REST API split into modules (auth, user, game, user-game). Every operation is its own use-case class, and services, repositories and infrastructure providers all sit behind interfaces. The frontend is an **Angular** single-page application with a dark theme.

## Features

| Feature | Description |
|---|---|
| Registration and login | Username, email and password, with client-side validation and pt-BR error messages |
| Token-based sessions | A 15-minute access token and a 7-day refresh token. The refresh token works only once and is revoked on logout |
| Automatic session renewal | The frontend renews the access token when a request returns `401` and retries it. A page reload restores the session silently |
| Game catalogue | Paginated grid with infinite scroll, skeleton loading and filters for 15 game types |
| Game details | Cover, summary, type, release date and, when the game is on the user's shelf, their progress and notes |
| Add to shelf | Status pills, a half-star rating component, hours played, start and finish dates, and notes up to 512 characters |
| My shelf | Grid of the user's games, newest first |
| Account management | View, update and delete your own account. Administrators can manage any account |
| Admin catalogue management | Create, update and delete games, and upload cover images (JPEG, PNG or WebP, up to 5 MB) |
| API documentation | Interactive Swagger UI with bearer-token authentication |

## How it works

### Architecture

```
Controller → Service (interface) → Use case (one class per operation) → Repository (interface) → Spring Data JPA → MySQL
                                                                      → Providers: cache (Redis), storage (S3/MinIO), JWT
```

- **Controllers** only handle HTTP: they validate request bodies with Bean Validation, take the logged-in user from the security context and choose status codes.
- **Services** group a module's use cases and turn entities into response DTOs.
- **Use cases** hold the business rules: existence checks, uniqueness checks and partial updates.
- **Repositories** are module interfaces implemented on top of Spring Data, so the use cases do not depend on Spring Data directly.
- A **global exception handler** turns domain exceptions into one JSON error format, `{ message, httpStatus, field }`, where `field` tells the frontend which input caused a validation or conflict error.

### Design patterns

- **Observer:** user creation, update and deletion notify registered observers (currently a logging observer).
- **Builder:** shelf entries (`UserGame`) are built with a fluent builder that requires the user, the game and the status up front.
- **Factory:** the frontend's authentication screen asks a factory which form component to render (login, register or forgot password).
- **GRASP Controller, High Cohesion and Low Coupling:** one controller per module, one class per use case, and interfaces between layers.

### Authentication and authorization

- **Two JWTs with separate secrets**, each with a `type` claim, so neither kind of token can be used in place of the other.
- **Single-use refresh tokens:** every refresh token carries a unique id. When it is used, the id is stored in Redis with an atomic `SET NX` command and an expiry equal to the token's remaining lifetime, so a second use is rejected and the key cleans itself up.
- **Login answers the same way for unknown users and wrong passwords.** Spring Security's authentication provider also compares a dummy password hash when the user does not exist, so the response time does not reveal which usernames exist.
- **User loaded on every request:** the security filter reads the user from the database for each authenticated request, so role changes and account deletions take effect immediately.
- **Role-based access:** `USER` and `ADMIN` roles, with admin-only endpoints protected by `@PreAuthorize`.
- **Object-level authorization by design:** shelf and account endpoints never take a user id. The user always comes from the token, so one user cannot even refer to another user's data.

### Data model (MySQL + Flyway)

- **Flyway** migrations create the schema and seed the reference data. Hibernate only validates that the entities match the schema.
- A shelf entry (`user_game`) has a **composite primary key** (user, game), mapped in JPA with `@EmbeddedId` and `@MapsId`. Deleting an account removes its shelf.
- Game types and completion statuses are **lookup tables** with fixed ids.
- The schema already includes genres and companies (developer, publisher, porting and support roles) for future features.
- Listing a user's shelf loads each game, its type and its status in a single query (JPA entity graph), avoiding the N+1 problem.

### Images and object storage

1. The cover upload is validated for presence, type (JPEG, PNG or WebP) and size (5 MB).
2. The image is uploaded to a MinIO bucket under a new random key (`games/{id}/cover/{uuid}.ext`).
3. The database is updated with the new key. If that update fails, the uploaded object is deleted. After success, the previous cover is removed.
4. The bucket is **private**. Every response that includes a game carries a **presigned URL**, valid for 15 minutes.

### Pagination

List endpoints use Spring's `Pageable` with sensible defaults and a maximum page size of 50, and return `{ content, page, size, totalElements, totalPages, last }`. The catalogue is sorted by name with the id as a tie-breaker, so pages stay stable.

### Frontend

- Built with **standalone components and signals**, without a state-management library.
- HTTP **interceptors** add the API base URL and the bearer token. When several requests fail with `401` at the same time, they share **one** refresh call.
- The access token is kept only in memory. The refresh token is stored in `localStorage`, and a **route guard** uses it to restore the session after a reload.
- **Infinite scroll** with a custom `IntersectionObserver` directive, plus protection against stale responses when the filter changes.
- A **half-star rating** component with hover preview, built from overlaid SVG stars.
- Typed error classes turn HTTP errors into pt-BR messages, including field-specific conflict messages ("this email is already in use").
- A **design-token** theme in Tailwind 4 (Tokyo Night-style palette, status colours, self-hosted Satoshi font).

## API overview

All routes except `/auth/*` and the documentation require a bearer access token.

- `POST /auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout`
- `GET / PATCH / DELETE /user` (your own account); `GET / PATCH / DELETE /user/{id}` (admin)
- `GET /game` (paginated, filter by type), `GET /game/{slug}`, `GET /game/{id}/cover`
- `POST /game`, `PATCH / DELETE /game/{id}`, `POST /game/{id}/cover` (admin)
- `POST / GET /user-game`, `GET / PATCH / DELETE /user-game/{gameId}` (your own shelf)

## Running locally

Infrastructure: in `backend/`, copy `.env.example` to `.env`, fill in the variables and run `docker compose up -d` to start MySQL, Redis and MinIO. Backend: `./mvnw spring-boot:run` (Flyway migrations run on startup; Swagger UI at `http://localhost:8080/swagger-ui.html`). Frontend: in `frontend/`, run `npm install` and `npm start`.

## Current status

The project is in active development. The catalogue, the add-to-shelf flow, game details and the shelf grid work end to end. Editing a shelf entry, password recovery, logout in the interface, avatars and exposing genres and companies are next on the list.

## Skills demonstrated

Java and Spring Boot REST APIs, a layered modular architecture with one class per use case, GoF and GRASP design patterns, Spring Security with stateless JWT authentication and role-based method security, single-use refresh tokens with Redis, JPA/Hibernate with composite keys and entity graphs, MySQL with Flyway migrations, S3-compatible object storage with presigned URLs, centralized error handling, OpenAPI documentation, Angular with standalone components, signals, interceptors and route guards, reactive forms with custom validators, Tailwind CSS design tokens, and Docker Compose.

## Links

- Repository: https://github.com/andregarcia0412/platinado
