# LookUp

## Quick facts

- **What it is:** a personal expense tracker with a web app and an Android mobile app, both connected to the same API.
- **Author:** André Paiva Garcia — developed solo, as a full-stack challenge project.
- **Started:** November 2025.
- **Main technologies:** NestJS, TypeScript, TypeORM, PostgreSQL, Passport + JWT, bcrypt, Nodemailer, React + Vite (web), React Native + Expo (mobile), Axios, Docker Compose.
- **Hosting:** web on Vercel, backend on Railway, Android APK built with Expo EAS.
- **Live web app:** https://lookup-finance.vercel.app
- **Android APK:** https://github.com/andregarcia0412/LookUp/releases/download/v1.0.2/lookup.apk
- **Repository:** https://github.com/andregarcia0412/LookUp

## Summary

LookUp helps a person keep track of their spending. After signing up, the user sees a dark-themed dashboard with their total spending, charts by category and over time, and an editable list of expenses. The mobile app focuses on the quick task of adding an expense on the go.

The project has one backend API and two clients (web and mobile) that share the same database.

## Features

- Sign up and log in, with a "remember me" option.
- Change password (requires the current password).
- "Forgot password" flow: the user receives an email with a reset link, valid for one hour and usable only once.
- Create, list, edit and delete expenses (name, category, description, amount and date).
- Dashboard with total expenses, number of transactions and daily average, plus charts by category and over time.
- Android app for adding expenses quickly.

## How it works

### Architecture

```
React + Vite (web)      ─┐
                         ├─► Axios ─► NestJS API ─► PostgreSQL (TypeORM)
React Native + Expo app ─┘            (Railway)
```

- **Backend (NestJS):** three feature modules — `user`, `auth` and `expense` — plus a mail service. It uses the standard NestJS style: controllers call services, services use TypeORM repositories, and request bodies are validated by DTOs with a global `ValidationPipe` that rejects unknown fields.
- **Database (PostgreSQL):** three tables — users, expenses and password-reset tokens.
- **Web (React + Vite):** deployed on Vercel as a single-page app with client-side routing.
- **Mobile (React Native + Expo):** distributed as an Android APK built with EAS Build.
- **Shared API client:** the web and mobile apps use an almost identical Axios module. A request interceptor adds the saved token to every request (`Authorization: Bearer`), and when the server answers `401` the session is cleared and the user goes back to the login screen. The web app stores the session in localStorage and the mobile app in AsyncStorage.

### Authentication

- Login uses **JWT** with Passport. The password is checked with **bcrypt**, and a wrong email or password returns the same generic message.
- **"Remember me"** issues a token with a longer lifetime; without it, the token expires sooner.
- Sign-up enforces a password policy: 8 to 32 characters with at least one lowercase letter, one uppercase letter, one number and one special character. Duplicate emails are rejected.

### Password reset

1. `POST /auth/forgot-password` always answers with the same message ("If the user exists, they will receive an email"), so it does not reveal which emails are registered.
2. If the account exists, the backend creates a random 64-character token (nanoid), stores it with an expiry of one hour, and sends an email with the reset link through **Nodemailer** (Gmail).
3. `PATCH /auth/reset-password` accepts the new password only if the token exists and has not expired, refuses reusing the current password, saves the new bcrypt hash and deletes the token so the link works only once.

### Development environment and deployment

- **Local:** Docker Compose starts PostgreSQL 15, the backend and the web frontend with hot reload.
- **Production:** web app on Vercel, API on Railway, Android APK built with Expo EAS and distributed as a download.
- Configuration through environment variables, with a committed `.env.example` template.

## Skills demonstrated

Full-stack development with NestJS and PostgreSQL, JWT authentication, password hashing and password policies, an email-based password-reset flow, building a web client (React) and a mobile client (React Native / Expo) on the same API, data visualisation in a dashboard, Docker Compose, and deploying to Vercel, Railway and EAS.

## Running locally

Copy `.env.example` to `.env`, fill in the values and run `docker compose up -d`: the frontend runs at `http://localhost:8080` and the API at `http://localhost:3000`. The mobile app runs with `npm install` and `npx expo start`, then scanning the QR code with Expo Go.

## Links

- Live web app: https://lookup-finance.vercel.app
- Android APK (v1.0.2): https://github.com/andregarcia0412/LookUp/releases/download/v1.0.2/lookup.apk
- Repository: https://github.com/andregarcia0412/LookUp
