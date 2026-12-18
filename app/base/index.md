# Portfolio Projects — Index

This is the list of projects in André Paiva Garcia's portfolio. Each project has its own file with full details (description, how it works, technologies and links). GitHub profile: https://github.com/andregarcia0412

André's background — education, professional experience (Laboratório Vortex and PET-Saúde), technical skills, publications, awards and extracurricular activities — is in `about-andre.md`.

## All projects at a glance

| Project | One-line description | Type | Main technologies | Solo or team | Context |
|---|---|---|---|---|---|
| Online Judge | Competitive-programming platform that runs and judges user code in 14 languages inside isolated Docker containers, with an AI tutor | Full-stack + AI | NestJS, React, PostgreSQL, FastAPI, Ollama, Docker | Solo | Personal project |
| ToraxScan AI | Classifies chest X-rays (Covid, Lung Opacity, Normal, Viral Pneumonia) with a CNN trained from scratch | Full-stack + AI | React, NestJS, Flask, PyTorch, Docker | Solo | Personal project |
| HEp-2 Cell Classification | DenseNet121 classifier for autoimmune-test fluorescence patterns, with per-class clinical error analysis; published article | AI research | Python, PyTorch, scikit-learn, Grad-CAM | Solo code; article with co-authors | Undergraduate research at UNIFOR |
| ShortyURL | URL shortener with random 8-character codes, click counting and rate limiting | Full-stack | NestJS, MongoDB, React, Tailwind | Solo | Personal project |
| Todo List | Task-list REST API with JWT auth, Redis single-use refresh tokens and S3 image uploads | Backend (+ React front) | Express 5, TypeScript, Prisma, PostgreSQL, Redis, S3/MinIO | Solo | Study project (learning Express) |
| LookUp | Personal expense tracker with a web dashboard and an Android app | Full-stack + mobile | NestJS, PostgreSQL, React, React Native, Expo | Solo | Full-stack challenge |
| GitStats CLI | Terminal tool that shows a GitHub user's top languages and profile/repository info | CLI | C++17, libcurl, GitHub GraphQL API | Solo | Personal project |
| Plate Identifier | Web app that tells which Brazilian state (MT, MS or TO) issued a Mercosul license plate | Frontend | React 19, TypeScript, Tailwind | Solo | University coursework |
| Music App | Terminal music social network with every data structure written from scratch | Console app | Java | Solo | Data Structures course (AV3) |
| Midnight Magic | Pinball game, a remake of the Atari 2600 Midnight Magic | Desktop game | Java, Swing | Solo | Object-Oriented Programming course |
| SinVision (Hackathon ProEnergia 2026) | Hourly electricity-load forecasting per region of Brazil's grid, with rooftop solar, plus a dashboard with an AI assistant — **1st place** | Hackathon, AI / data | Python, scikit-learn, Streamlit, Ollama | Team of 5 | Hackathon ProEnergia 2026 (IEL Ceará / Casa dos Ventos) |
| Lastro (Hackathon STS 2026) | AI decision support to check whether R&D projects qualify for Brazil's Lei do Bem, with a cited source for every claim | Hackathon, AI / full-stack | FastAPI, MongoDB, Ollama LLMs, React | Team of 4 | Hackathon STS 2026 (Banco do Nordeste / Hubine + SEBRAE) |
| Expenses API | Expense-tracking REST API with JWT auth, per-user data and OpenAPI docs generated from Zod schemas | Backend | Express 5, Prisma 7, MySQL, Zod, JWT | Solo | University coursework |
| F1 Data Analysis | Interactive dashboard of 75 seasons of Formula 1 data: drivers, Grands Prix, circuits and teammate duels | Data / dashboard | Python, Streamlit, pandas, Apache ECharts | Solo | Study project |
| CountryList | Android app that lists the world's countries, filters them by continent and shows details from the REST Countries API | Mobile (native Android) | Kotlin, Jetpack Compose, Retrofit, Coil | Solo | University coursework |
| Logic Calculator (Calculadora Lógica) | Desktop calculator that validates propositional formulas, builds their truth tables and classifies them as tautology, contradiction or contingency | Desktop app | Java, Swing | Team of 3 | Course "Resolução de Problemas de Natureza Discreta" (UNIFOR) |
| Compartilha Mais | Referral web app where users earn points and levels for friends who sign up through their link | Full-stack | Spring Boot, JDBC, MySQL, vanilla JavaScript | Solo | Vortex – UNIFOR selection process |
| Portfolio Backend | RAG chat API behind the AI assistant on André's portfolio website: answers questions about his projects grounded only in his own documentation | Backend + AI | FastAPI, LangChain, Google Gemini, ChromaDB, Redis, Docker | Solo | Personal project |
| Platinado | Virtual game shelf: users log status, hours, dates, star rating and notes for games from a shared catalogue | Full-stack | Spring Boot, Spring Security, MySQL, Flyway, Redis, MinIO, Angular, Tailwind | Solo | Study project on design patterns (GoF and GRASP), in development |

## Projects grouped by area

- **Artificial intelligence and machine learning:** HEp-2 Cell Classification, ToraxScan AI, SinVision, Lastro, Online Judge (AI tutor and complexity analysis), Portfolio Backend (RAG assistant).
- **Medical imaging:** HEp-2 Cell Classification, ToraxScan AI.
- **LLMs and AI agents:** Lastro (multi-agent pipeline with grounded citations), SinVision (dashboard assistant), Online Judge (custom Ollama models), Portfolio Backend (RAG chat assistant with Gemini and ChromaDB).
- **Backend and APIs:** Online Judge, ShortyURL, Todo List, LookUp, ToraxScan AI, Lastro, Expenses API, Compartilha Mais, Portfolio Backend, Platinado.
- **Full-stack web:** Online Judge, ShortyURL, LookUp, ToraxScan AI, Lastro, Compartilha Mais, Platinado.
- **Mobile:** LookUp (React Native + Expo), CountryList (native Android with Kotlin + Jetpack Compose).
- **Frontend:** Plate Identifier, plus the frontends of the full-stack projects.
- **Data science and time series:** SinVision.
- **Data analysis and dashboards:** F1 Data Analysis, SinVision.
- **Systems and low-level programming:** GitStats CLI (C++).
- **Java, data structures and OOP:** Music App, Midnight Magic, Logic Calculator, Compartilha Mais (Spring Boot), Platinado (Spring Boot, GoF and GRASP patterns).
- **Algorithms, parsing and discrete math:** Logic Calculator (shunting-yard, truth tables, propositional logic).
- **Desktop apps:** Logic Calculator, Midnight Magic (both Java Swing).
- **Games:** Midnight Magic.

## Projects grouped by main technology

- **NestJS:** Online Judge, ShortyURL, LookUp, ToraxScan AI.
- **Express:** Todo List, Expenses API.
- **Spring Boot:** Compartilha Mais, Platinado.
- **FastAPI:** Lastro, Online Judge (LLM microservice), Portfolio Backend.
- **Flask:** ToraxScan AI (AI microservice).
- **React:** Online Judge, ShortyURL, LookUp, ToraxScan AI, Plate Identifier, Lastro, Todo List.
- **Angular:** Platinado.
- **React Native / Expo:** LookUp.
- **Kotlin / Jetpack Compose (Android):** CountryList.
- **Vanilla JavaScript (no framework):** Compartilha Mais.
- **Java Swing:** Logic Calculator, Midnight Magic.
- **Streamlit:** SinVision, F1 Data Analysis.
- **pandas:** F1 Data Analysis, SinVision.
- **Apache ECharts:** F1 Data Analysis.
- **PyTorch:** HEp-2 Cell Classification, ToraxScan AI.
- **scikit-learn:** SinVision, HEp-2 Cell Classification (metrics).
- **Ollama / LLMs:** Online Judge, SinVision, Lastro.
- **Google Gemini:** Portfolio Backend (chat model and embeddings).
- **LangChain:** Portfolio Backend.
- **RAG / vector databases (ChromaDB):** Portfolio Backend.
- **Prisma:** Todo List, Expenses API.
- **Zod:** Todo List, Expenses API, ShortyURL (frontend).
- **PostgreSQL:** Online Judge, LookUp, Todo List, ToraxScan AI.
- **MySQL:** Expenses API, Compartilha Mais, Platinado.
- **Flyway:** Platinado.
- **MongoDB:** ShortyURL, Lastro.
- **Redis:** Todo List, Portfolio Backend, Platinado.
- **S3 / MinIO object storage:** Todo List, Platinado.
- **Docker / Docker Compose:** Online Judge, ShortyURL, Todo List, LookUp, ToraxScan AI, Lastro, Expenses API, Portfolio Backend, Platinado (infrastructure).
- **TypeScript:** Online Judge, ShortyURL, Todo List, LookUp, ToraxScan AI, Plate Identifier, Lastro, Platinado.
- **JavaScript:** Expenses API, Compartilha Mais.
- **Python:** HEp-2 Cell Classification, ToraxScan AI, SinVision, Lastro, Online Judge, F1 Data Analysis, Portfolio Backend.
- **Java:** Music App, Midnight Magic, Logic Calculator, Compartilha Mais, Platinado.
- **Kotlin:** CountryList.
- **C++:** GitStats CLI.

## Achievements

- **1st place** at the Hackathon ProEnergia 2026 with SinVision (Equipe Corrupião).
- **Published scientific article** at UNIFOR's XXXII Encontro de Iniciação à Pesquisa (October 2026): "Classificação de padrões em células HEp-2 com DenseNet121: avaliação por classe".
- **GitStats CLI published** as a Linux package on the AUR and as a `.deb`.

## Live links

- ShortyURL: https://www.shortyurl.com.br/
- LookUp (web): https://lookup-finance.vercel.app
- Plate Identifier: https://identificador-placas.vercel.app
- Lastro: https://sts-hackathon.vercel.app
- F1 Data Analysis: https://formula-1-data-analysis.streamlit.app/

## Files

- `about-andre.md` (profile and résumé, not a project)
- `online-judge.md`
- `toraxscan-ai.md`
- `hep2-cell-classification.md`
- `shortyurl.md`
- `todo-list.md`
- `lookup.md`
- `gitstats-cli.md`
- `plate-identifier.md`
- `music-app.md`
- `midnight-magic.md`
- `sinvision-proenergia-hackathon.md`
- `lastro-sts-hackathon.md`
- `expenses-api.md`
- `f1-data-analysis.md`
- `country-list.md`
- `logic-calculator.md`
- `compartilha-mais.md`
- `portfolio-backend.md`
- `platinado.md`
