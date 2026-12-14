# Online Judge

## Quick facts

- **What it is:** a self-hosted competitive-programming platform that compiles, runs and judges code submitted by users in 14 programming languages.
- **Author:** André Paiva Garcia — personal project, developed solo.
- **Type:** full-stack web application with an AI microservice.
- **Started:** December 2025.
- **Main technologies:** NestJS 11, TypeScript, React 19, Vite, Tailwind CSS, Monaco Editor, PostgreSQL 15, TypeORM, FastAPI (Python), Ollama (llama3.2), Docker and Docker Compose.
- **Repository:** https://github.com/andregarcia0412/online_judge

## Summary

Online Judge is a platform similar in spirit to sites like Codeforces or Beecrowd: users pick a problem, write a solution in a browser code editor, and the system runs the code against hidden test cases and returns a verdict (accepted, wrong answer, time limit exceeded, and so on).

The hardest part of an online judge is that its core feature is running arbitrary code written by strangers on your own server. The project was built to tackle that problem directly and to practise backend architecture under real constraints: untrusted input, hard timeouts, resource limits and keeping the damage contained if a submission is malicious. Every submission runs inside a disposable, network-isolated Docker container.

It also includes an AI tutor that gives hints without handing over solutions, and an AI complexity analyser that returns the Big-O of a code snippet.

## Features

- **Multi-language judging:** 14 languages, both compiled and interpreted, each with its own container image.
- **Isolated execution:** one throwaway container per run, with capped memory, CPU and number of processes, and no network access.
- **Eight verdicts:** accepted, wrong answer, presentation error, compilation error, runtime error, time limit exceeded, submission error and pending.
- **Per-test-case evaluation:** stops at the first failing test case and reports peak memory and worst-case runtime across cases.
- **Playground mode:** run code against custom input without submitting it to a problem ("Run" vs "Submit").
- **AI tutor:** a chat assistant that gives hints, explains concepts and helps find bugs, but deliberately refuses to give working solutions. It answers in the language the user wrote in.
- **Complexity analysis:** a second AI model that returns the time complexity (Big-O) of a snippet.
- **Problem authoring:** problems, categories and test cases can be managed through the API and the UI.
- **Authentication:** JWT access and refresh tokens, bcrypt password hashing, and password reset by email with attempt limits.
- **Rate limiting:** a global throttling guard on every route.
- **Submission streaks:** tracks how many consecutive days a user has been active.
- **Points and statistics:** users earn a problem's points the first time they solve it; problems track how many submissions and acceptances they received.
- **In-browser editor:** Monaco (the editor that powers VS Code) with language switching.

## How it works

### Architecture

The system is made of five containers orchestrated by Docker Compose on a private network:

1. **Frontend** — React 19 + Vite + Tailwind CSS + Monaco editor (port 8080).
2. **Backend API** — NestJS 11 + TypeORM (port 3000). Handles authentication, problems, submissions and judging. It is the only service that talks to the Docker daemon.
3. **LLM microservice** — FastAPI (Python, port 8000). Fronts the AI models. It never runs user code.
4. **Ollama** — runs the two custom language models (port 11434).
5. **PostgreSQL 15** — the main database.

The code being judged runs in a sixth kind of container: short-lived **runner containers**, one per execution, with no network route back to the application.

### Submission flow

1. The user writes code in the Monaco editor and clicks Submit.
2. The frontend sends the code, the language and the problem id to the backend (`POST /submission`).
3. For each test case, the backend creates a fresh runner container, injects the source code, compiles it if the language is compiled, runs it with the test input, and compares the output with the expected output.
4. The first failing test case stops the evaluation and determines the verdict. If every case passes, the verdict is "accepted".
5. The submission, the verdict, the peak memory and the runtime are saved in PostgreSQL, and the user's statistics (points, solved count, streak) are updated in the same database transaction.
6. The frontend shows the verdict to the user.

### Execution sandbox

Every execution gets a fresh container that is destroyed afterwards. Hardening applied:

| Control | Value | Prevents |
|---|---|---|
| Memory | 128 MB | Exhausting the host's memory |
| CPU | 1 core | Starving other submissions |
| Process limit | 32 | Fork bombs |
| Network | none | Data exfiltration and outbound abuse |
| Auto-remove | enabled | Leftover containers between runs |
| Run timeout | 2 s | Infinite loops |
| Compile timeout | 15 s | Pathological compile times |
| Output cap | 10,000 characters | Flooding the server with output |

Two design details:

- **Source code never touches a shell.** It is packed into a tar stream and injected through the Docker archive API, so there is no string interpolation between user input and a command line, which removes the usual command-injection risk.
- **Compilation and execution are measured separately.** A compile failure returns "compilation error" without running anything, and peak memory is sampled live from the container's stats stream during execution.

The backend uses the `dockerode` library to control Docker, and the Docker socket is mounted into the backend container so it can create sibling containers.

### Supported languages

C, C++, C#, Go, Java, Kotlin and Rust (compiled); Clojure, JavaScript, Lua, PHP, Python, Ruby and TypeScript (interpreted). All language images are pulled once when the API starts and cached, so the first submission in a language does not pay a download cost. Adding a new language only requires one entry in a configuration file.

### Verdicts

- **accepted** — output matched on every test case.
- **wrong answer** — output differed in content.
- **presentation error** — the answer is right but whitespace or line breaks differ. The output is normalised (line endings, collapsed whitespace, trailing newlines) and compared again before deciding the submission is actually wrong. This is what separates a real judge from a simple string comparison.
- **compilation error** — the source failed to compile.
- **runtime error** — the program exited with a non-zero code.
- **time limit exceeded** — the program ran past the time limit.
- **submission error** — the judge failed to produce a result.
- **pending** — queued, not judged yet.

### AI assistant

A dedicated FastAPI microservice talks to two Ollama models, each built from its own custom Modelfile and tuned for a different job:

| Model | Base model | Temperature | Purpose |
|---|---|---|---|
| Chat / tutor model | llama3.2 3B | 0.8 | Hints, concept explanations, debugging guidance |
| Evaluation model | llama3.2 1B | 0 | Time-complexity analysis (Big-O only) |

The tutor is instructed never to hand over working solutions; it explains, hints and asks guiding questions instead. The complexity analyser runs deterministically (temperature 0) with a strict output format so its answer can be parsed by code.

The microservice is only reachable from inside the Docker network and requires an internal API key header (`X-API-PASSWORD`), compared in constant time.

### Authentication

- Login returns an **access token** and a **refresh token**, signed with two different secrets. The refresh endpoint issues a new pair (token rotation).
- Passwords are hashed with bcrypt.
- Password reset works through an emailed code (sent with Resend), with a maximum number of attempts before the code is invalidated.
- On the frontend, an Axios interceptor refreshes the access token automatically when it expires, so the user is not logged out mid-session. "Remember me" decides whether the session is kept in localStorage or sessionStorage.

## Backend architecture and code organisation

- The backend follows a **ports and adapters (hexagonal)** layout: every module exposes its dependencies as interfaces (`*Port` symbols) and receives the concrete implementations through NestJS dependency injection.
- The judge itself sits behind a `CodeRunnerProviderPort` interface, so the Docker-based runner is an interchangeable adapter rather than a hard-coded dependency.
- Business logic lives in single-responsibility **use cases** (for example `create.use-case.ts`, `update-streak.use-case.ts`), which keeps controllers thin and makes the rules testable without a database.
- Environment variables are validated at startup with Joi: the application refuses to boot with a missing or malformed value.
- Requests are validated globally with NestJS `ValidationPipe` (`whitelist` + `forbidNonWhitelisted`), so unknown fields are rejected.
- Swagger documentation is generated automatically and served at `/docs`.
- Sample problems and test cases can be seeded on boot.

## Testing

- 41 unit test files cover the use cases, the test runner and the code runner. Repositories and the Docker provider are mocked, so the suite runs without containers.
- End-to-end tests with Jest.
- A separate load test fires concurrent submissions at a running instance to check that the judge holds up under parallel load.

## API overview

- **Auth:** register, login, refresh, forgot password, reset password.
- **Users:** create, get/update/delete the current user.
- **Problems, categories and test cases:** full CRUD.
- **Submissions:** submit, run in playground, list, list my submissions, get by id.
- **AI:** `POST /llm/ask` (tutor) and `POST /llm/analyze` (complexity).
- **System:** health and info endpoints.

## Running locally

Requires Docker and Docker Compose (about 8 GB of disk for language images and models). Copy the three `.env.example` files, fill them in, and run `docker compose up --build`. The frontend is at `http://localhost:8080`, the API at `http://localhost:3000` and Swagger at `http://localhost:3000/docs`.

## Roadmap

Planned next steps: a job queue for submissions, database migrations, contests with live scoreboards, per-problem time and memory limits, and a CI pipeline.

## Skills demonstrated

Secure execution of untrusted code, container orchestration, Docker API programming, NestJS with hexagonal architecture, JWT authentication with refresh rotation, microservices communication, integrating local LLMs with custom Ollama Modelfiles, prompt design, React frontend with a code editor, and automated testing.

## Links

- Repository: https://github.com/andregarcia0412/online_judge
