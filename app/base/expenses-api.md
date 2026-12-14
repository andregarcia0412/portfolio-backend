# Expenses API

## Quick facts

- **What it is:** a REST API for personal expense tracking. Users register, log in and manage their own expenses, each with a description, amount, date and category.
- **Author:** André Paiva Garcia — developed solo.
- **Context:** university coursework.
- **Started:** November 2026.
- **Type:** backend REST API.
- **Main technologies:** Node.js, Express 5, JavaScript (ES modules), Prisma 7 with the MariaDB driver adapter, MySQL 8.4, Zod 4, zod-openapi + Swagger UI, jsonwebtoken (JWT), bcrypt, Docker Compose.
- **Repository:** https://github.com/andregarcia0412/expenses-api

## Summary

Expenses API is the backend of an expense tracker. A user creates an account, logs in to receive a **JWT access token**, and then creates, lists, filters, updates and deletes their own expenses. Expenses belong to shared **categories** (Food, Transport, Housing, Leisure, Health, Education), which are seeded into the database. Every user can only see and change their own data.

The API is built with **Express 5** and **Prisma 7** over **MySQL**, uses **Zod** schemas to validate requests and to shape responses, and generates its **OpenAPI 3.1** documentation from those same schemas, served with Swagger UI. A seeded test user (`teste@email.com` / `123456`) makes it possible to try every endpoint from the documentation page.

## Features

- Registration and login with JWT authentication.
- View, update and delete your own account; deleting it also deletes your expenses.
- Create, read, update (full replacement) and delete expenses.
- List your expenses, newest first, optionally filtered by category.
- List the available categories.
- Validation of every request body, path id and query parameter, with field-level error messages.
- Interactive API documentation (Swagger UI) and the raw OpenAPI document.
- Idempotent seed data: categories, a test user and sample expenses.

## How it works

### Request flow

```
Client → express.json → /api/v1 router → auth middleware (Bearer JWT → user id)
       → Controller (Zod validation, id parsing) → Service (Prisma queries, business rules)
       → Response schema (shapes and filters the output)
Any error → global error-handling middleware → standard JSON error
```

Express 5 forwards errors thrown in async handlers to the error middleware automatically, so the controllers have no `try/catch` blocks.

### Architecture

The code is organised in layers: routes, controllers, services, schemas, middlewares, errors and API docs, each in its own folder. Controllers parse and validate the input and choose the status code, while services hold the database queries and business rules.

### Authentication and authorization

- Passwords are hashed with **bcrypt** (cost 12); the maximum length is 72 characters, the limit bcrypt actually uses.
- Login returns a signed **JWT** whose subject is the user id. The same message is returned for an unknown email or a wrong password.
- The auth middleware accepts `Authorization: Bearer <token>`, verifies the token with the **HS256 algorithm pinned** (blocking algorithm-confusion attacks), and validates that the subject is a positive integer before using it.
- **The user is always taken from the token.** The `/users` routes have no id in the path, and expenses are looked up with both their id **and** the user id in the same query, so another user's expense is simply "not found".

### Data model

- Three tables: `User`, `Category` and `Expense`, with unique emails and unique category names, and indexes on the expense foreign keys.
- Amounts are stored as **`DECIMAL(18,2)`**, an exact type for money, and the API only accepts positive values with at most two decimal places.
- Deleting a user cascades to their expenses (added in a dedicated migration). Categories in use cannot be deleted.
- Prisma 7 uses the MariaDB driver adapter (compatible with MySQL) with a connection pool. Migrations are versioned and applied with `prisma migrate deploy`.
- The seeds can be run more than once safely: categories skip duplicates, the test user is upserted, and sample expenses are only created if the user has none.

### Validation, responses and errors

- **Zod schemas** validate request bodies (description length, amount, ISO date, category id), and a helper validates path ids as positive integers within MySQL's `INT` range.
- An unknown category id in the body returns `400`, since the input references something missing, while a missing expense in the URL returns `404`.
- **Responses also pass through Zod schemas**, which remove internal fields such as the password hash and convert the database decimal into a JSON number.
- One error format for the whole API: `{ message, statusMessage }`, plus `errors` with per-field messages for validation failures. Prisma's unique-constraint and record-not-found errors become `409` and `404`, and malformed JSON becomes `400`.

### API documentation

The OpenAPI 3.1 document is generated with **zod-openapi** from the same Zod schemas the code validates with, so the docs always match the behaviour. Swagger UI is served at `/api/v1/docs` (with a Bearer "Authorize" button) and the JSON at `/api/v1/docs.json`.

## API overview

All routes are under `/api/v1`; everything except `/auth/*` and the health check requires a Bearer token.

- `GET /`: health check
- `POST /auth/register`, `POST /auth/login`
- `GET / PATCH / DELETE /users`: the authenticated user
- `GET /categories`
- `POST /expenses`, `GET /expenses?categoryId=`
- `GET / PUT / DELETE /expenses/:id`

## Running locally

Requires Node.js 22.18 or newer and MySQL 8 (or Docker). Run `npm install`, copy `.env.example` to `.env`, start MySQL with `docker compose up -d`, then run `npx prisma generate`, `npm run migration:run`, `npm run seed` and `npm run dev`. The API runs at `http://localhost:3000/api/v1` and the docs at `/api/v1/docs`.

## Skills demonstrated

Express 5 REST API design, JWT authentication and secure token verification, password hashing with bcrypt, object-level authorization, MySQL with Prisma 7 (migrations, relations, cascades, seeds, driver adapters), exact decimal handling for money, request and response validation with Zod, OpenAPI generation and Swagger UI, centralized error handling, and Docker Compose.

## Links

- Repository: https://github.com/andregarcia0412/expenses-api
