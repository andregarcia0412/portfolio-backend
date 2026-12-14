# Compartilha Mais

## Quick facts

- **What it is:** a referral web app. Users sign up, receive a personal referral link, share it on social networks, and earn points and levels for every friend who signs up through it.
- **Author:** André Paiva Garcia — developed solo.
- **Context:** built for the selection process of **Vortex – UNIFOR**.
- **Started:** October 2025.
- **Type:** full-stack web application (REST API + static frontend).
- **Main technologies:** Java 21, Spring Boot 3.5, JDBC, MySQL, jBCrypt, HTML, CSS, JavaScript, Vite 7.
- **Repository:** https://github.com/andregarcia0412/compartilha-mais

## Summary

Compartilha Mais ("share more") is a gamified referral system. After registering, each user sees a dashboard with a personal link such as `auth.html?ref=42`. Every new person who creates an account through that link gives the referrer **one point**, and every **five points** raise the referrer one **level**, shown as a circular progress ring. The link can be copied or shared directly on WhatsApp, Facebook and Telegram. The interface is in Portuguese.

The backend is a **Spring Boot** REST API that uses **plain JDBC with hand-written SQL** over MySQL and **server-side sessions** for login. The frontend is built with **vanilla HTML, CSS and JavaScript** (no framework), using Vite as the development server. According to the README, AI was used during development to draft the README skeleton, help debug errors and explain new concepts.

## Features

| Feature | Description |
|---|---|
| Registration and login | Name, email and password, with client-side validation and a password visibility toggle |
| Session-based authentication | The user stays logged in through a server-side session cookie |
| Personal referral link | Each user gets a link carrying their id as the `ref` query parameter |
| Points for referrals | Each friend who signs up through the link adds one point to the referrer |
| Levels | One level every five points, with a circular progress ring and a message saying how many points are left |
| Social sharing | One-click share to WhatsApp, Facebook and Telegram, plus copy-to-clipboard |
| Responsive auth page | On desktop, a sliding panel switches between sign-in and sign-up; on mobile, tabs |
| Logout | Ends the server session |

## How it works

### Architecture

- **Backend:** a classic layered Spring Boot application, with a `UserController` (REST endpoints, session handling, CORS) that calls a `UserService` (SQL queries, password hashing, referral reward), which gets JDBC connections from a `DBConnection` component configured with environment variables (`DB_URL`, `DB_USER`, `DB_PASSWORD`, `PORT`).
- **Frontend:** two HTML pages: `auth.html` (sign-in and sign-up) and `index.html` (the dashboard). Each has its own JavaScript module and stylesheet. The API base URL comes from a Vite environment variable.

### Authentication with sessions

- On login or registration the API stores the user's id, name, email and points in the **HTTP session**, and the browser keeps the session cookie.
- The frontend sends every request with `credentials: 'include'`, and the API allows the frontend's origin with credentials through `@CrossOrigin`.
- The dashboard calls `GET /user/me` when it loads; if there is no session, the user is redirected to the sign-in page.
- Passwords are hashed with **bcrypt** (jBCrypt) before being stored, and login returns the same message for an unknown email or a wrong password.

### Referrals and points

1. The dashboard builds the referral link from the logged-in user's id.
2. When a friend opens the link, the sign-up page reads the `ref` parameter and sends it as `referrerId` with the registration.
3. After inserting the new user, the backend rewards the referrer with a single SQL statement, `UPDATE ... SET points = points + 1`, so the increment is atomic in the database even when several friends sign up at the same time.

### Levels

The level is computed in the browser as `1 + floor(points / 5)`, and the progress inside the current level (`points % 5`) is drawn as a CSS `conic-gradient` ring, with no images or chart library.

### Data access

All queries are written by hand with JDBC **`PreparedStatement`s** (parameterised, so they are safe from SQL injection) inside try-with-resources blocks, which always close connections and statements. Registration reads the auto-generated id with `RETURN_GENERATED_KEYS`. The single table, `tb_user`, stores the id, name, email, password hash and points.

### Frontend details

- The desktop sign-in/sign-up panel slides with CSS transitions; the texts fade out, swap mid-animation and fade back in.
- A `matchMedia` listener switches between the desktop and mobile layouts when the window crosses 1000 px.
- To avoid a visual flash on first load, the page stays hidden with transitions disabled until the web fonts are ready, and is then revealed on the next animation frame.

## API

All routes are under `/user`:

- `POST /user`: register (with an optional `referrerId`) and start a session.
- `POST /user/login`: log in and start a session.
- `POST /user/logout`: end the session.
- `GET /user/me`: the logged-in user (from the session).
- `GET /user` and `GET /user/{id}`: list users and get one user.

## Running locally

Backend: in `backend/`, set the `DB_URL`, `DB_USER` and `DB_PASSWORD` environment variables for a MySQL database and run `mvn clean install` and `mvn spring-boot:run` (port 8080). Frontend: in `frontend/projeto-vortex/`, run `npm install` and `npm run dev` (port 5173).

## Skills demonstrated

Java and Spring Boot REST APIs, JDBC and SQL without an ORM, MySQL, session-based authentication with cookies and CORS, password hashing with bcrypt, atomic database updates, a referral and gamification system, vanilla JavaScript DOM programming, responsive CSS layouts and transitions, and social-media share links.

## Links

- Repository: https://github.com/andregarcia0412/compartilha-mais
