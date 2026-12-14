# Todo List

## Quick facts

- **What it is:** a to-do list application whose main part is a complete REST API: users create task lists, add tasks with status, priority, deadline and position, and attach images.
- **Author:** André Paiva Garcia — developed solo, as a project to study Express.
- **Year:** 2026.
- **Main technologies:** Express 5, TypeScript, PostgreSQL 18, Prisma 7, Redis 8 (ioredis), S3-compatible object storage (AWS SDK, MinIO locally), Zod 4, zod-openapi + Swagger UI, jsonwebtoken, bcrypt, multer, file-type, Pino, Docker Compose. Frontend with React 19, Vite, Tailwind CSS 4, MUI and React Router.
- **Repository:** https://github.com/andregarcia0412/todo-list

## Summary

Todo List is a task-management application. A user registers, creates **task lists**, fills them with **tasks** (each with a title, description, status, priority, deadline and position) and can attach one image to their profile (avatar), to each list and to each task.

The project focuses on the backend. Other projects in the portfolio use NestJS, which provides modules, dependency injection and validation out of the box. This project builds the same kind of structure **by hand on top of Express**, to understand what a framework like NestJS does behind the scenes: the dependency wiring is a plain object, validation is an explicit Zod `parse()`, and error handling is an Express error middleware.

## Features

- Registration, login, token refresh and logout with JWT.
- Profile management (view, update and delete your own account) and avatar upload.
- Create, list (paginated), update and delete task lists, with an optional image.
- Create, list (paginated), update and delete tasks inside a list, with an optional image.
- Task status (`TODO`, `DOING`, `DONE`) and priority (`LOW`, `MEDIUM`, `HIGH`).
- Interactive API documentation (Swagger UI) generated from the same Zod schemas used for validation.

## How it works

### Request flow

```
Client → pino-http logger → express.json → /api/v1 router → auth middleware
       → multer (upload routes) → Controller (parse params + Zod)
       → Service (business rules + ownership checks) → Repository (Prisma)
                                                     → Providers (S3, Redis, bcrypt, JWT)
Any error, sync or async → global error handler → standard JSON error response
```

Express 5 forwards errors thrown in async handlers to the error middleware automatically, so controllers do not need `try/catch` blocks.

### Architecture

- Code is organised **by feature** in modules (`auth`, `user`, `task-list`, `task`), each with routes, controller, service, DTOs, interfaces (ports), repository and docs.
- **Hand-made ports and adapters, without a dependency-injection framework:** every service depends on interfaces, and a single file (`container.ts`, the composition root) builds the whole object graph.
- Shared providers, each defined by an interface with one implementation: cache (Redis), hashing (bcrypt), logging (Pino) and storage (S3).

### Data model (PostgreSQL + Prisma)

- Ownership is a chain: **User → TaskList → Task**. Deleting a user removes their lists and tasks automatically (cascade delete).
- **Status and priority are lookup tables**, not enums: adding a new value is an `INSERT`, not a schema migration. The API still exposes them as strings, restricted by Zod.
- Images are stored as an object-storage key, not as a URL. Each foreign key has an explicit index.
- Prisma 7 with the new TypeScript client generator and the `pg` driver adapter. Migrations are versioned, and seeds insert the lookup values and can be run more than once safely.
- Tasks are ordered by position, then by newest first.

### Authentication

- **Two JWTs with separate secrets:** a short-lived access token (sent as `Authorization: Bearer`) and a refresh token. Both secrets must be at least 32 characters.
- **Single-use refresh tokens:** each refresh token has a unique id. When it is used (refresh or logout), its id is stored in Redis with an atomic `SET NX` command and an expiry equal to the token's remaining lifetime. A second use of the same token is rejected. Redis cleans the key up by itself when the token would have expired anyway.
- **Login does not reveal which emails exist:** "email not found" and "wrong password" return the same message and status. When the email does not exist, bcrypt still runs against a dummy hash, so the response time is the same in both cases.
- Inactive users are blocked with `403` only after the password is checked.

### Authorization

- There is no `/user/:id` route: the user is always taken from the token (`/user/me`), so one user cannot even request another user's profile.
- Every service checks that the caller **owns** the resource. For tasks, it checks that the list belongs to the user **and** that the task belongs to that list.
- "Does not exist" and "belongs to someone else" both return `404`, so resource ids cannot be probed.

### Image uploads and object storage

1. **multer** receives the file in memory (maximum 2 MB, one file). Files over the limit return `413`.
2. The file type is checked from its **actual bytes** (magic bytes, with the `file-type` library), not from its name or declared content type. Only JPEG, PNG and WebP are accepted.
3. The image is uploaded to an S3-compatible bucket with a new random key that mirrors ownership, for example `users/{userId}/task-lists/{listId}/image/{uuid}.png`.
4. The database is updated with the new key. If that update fails, the uploaded object is deleted. After success, the previous image is removed.
5. The bucket is **private**. Every response includes a **presigned URL** (valid for 15 minutes) that lets the browser load the image temporarily.

Deleting a user or a list removes every object under its key prefix in one call, mirroring the database's cascade delete. Locally, MinIO acts as the S3 server; the code uses separate internal and public endpoints so the presigned URLs work from the browser.

### Validation, errors and docs

- Request bodies, parameters and query strings are validated with **Zod 4**.
- One error format for the whole API: `{ message, statusMessage, errors? }`, built from a hierarchy of custom error classes; Prisma and multer errors are translated into the right HTTP status.
- List endpoints accept `?page=` and `?limit=` (up to 100) and return `{ data, meta: { page, limit, total, totalPages } }`. The page and the total count are read in the same database transaction.
- Responses go through DTOs that remove the password hash and storage keys, flatten relations, and add the image URL.
- The **OpenAPI 3.1** document is generated from the same Zod schemas the controllers use, so the documentation always matches the code. Swagger UI is served at `/docs` outside production.

### Configuration, logging and environment

- Environment variables are validated with a Zod schema at startup; the process exits if the `.env` is invalid.
- Structured logging with **Pino** and `pino-http` (pretty output in development).
- **Docker Compose** runs PostgreSQL, Redis and MinIO, including an initialisation step that creates the bucket.

## API overview

All routes are under `/api/v1`; everything except `/auth/*` requires a Bearer access token.

- `POST /auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout`
- `GET / PATCH / DELETE /user/me`, `PUT / DELETE /user/me/avatar`
- `POST / GET /task-list/me`, `PATCH / DELETE /task-list/:id/me`, `PUT / DELETE /task-list/:id/me/image`
- `POST / GET /task-list/:taskListId/tasks`, `PATCH / DELETE /task-list/:taskListId/tasks/:id`, `PUT / DELETE /task-list/:taskListId/tasks/:id/image`

## Skills demonstrated

Express 5 with TypeScript, building a layered architecture and dependency wiring without a framework, PostgreSQL with Prisma (relations, migrations, seeds), JWT authentication with single-use refresh tokens in Redis, protection against account enumeration and timing attacks, object-level authorization, secure file uploads, S3 object storage with presigned URLs, schema validation and OpenAPI generation with Zod, structured logging, and Docker Compose.

## Links

- Repository: https://github.com/andregarcia0412/todo-list
