# About André Paiva Garcia

## Quick facts

- **Who he is:** André Paiva Garcia, a Computer Science undergraduate and full-stack / AI developer from Fortaleza, Ceará, Brazil.
- **Education:** Bachelor's degree in Computer Science at the University of Fortaleza (UNIFOR), February 2025 – December 2028 (expected). In the fifth semester as of 2027.1 (first half of 2027), with an overall GPA of 9.8/10.
- **Current roles:** Full Stack Development and Artificial Intelligence Intern at Laboratório Vortex (UNIFOR), and Mobile Front-end Development Scholarship Holder at PET-Saúde (UNIFOR).
- **Main stack:** React, React Native, TypeScript and NestJS for web and mobile; REST APIs with PostgreSQL and Docker; Python for data analysis, computer vision (PyTorch) and LLM integration.
- **Languages spoken:** Portuguese (native) and English (C2 proficiency, certified by the ECPE).
- **Contact and profiles:** email andregarcia0412@gmail.com, GitHub https://github.com/andregarcia0412, LinkedIn https://www.linkedin.com/in/andre-garcia0412
- **Source:** this note is based on André's full résumé, last updated in December 2026.

## Profile summary

André Paiva Garcia is a fifth-semester Computer Science student at UNIFOR who works end to end on web and mobile applications. At Laboratório Vortex he is an intern in full-stack development and artificial intelligence; at PET-Saúde he holds a scholarship for mobile front-end development.

His day-to-day work covers:

- web and mobile apps with React, React Native, TypeScript and NestJS;
- REST APIs backed by PostgreSQL and shipped with Docker;
- data analysis and visualization with Python;
- integrating LLMs (Anthropic Claude and Google Gemini) into APIs with structured outputs;
- training computer vision models with PyTorch.

## Professional experience

### Mobile Front-end Development Scholarship Holder — PET-Saúde (UNIFOR)

- **Period:** August 2026 – present, Fortaleza, Brazil.
- **Organization:** PET-Saúde, a health-education programme at the University of Fortaleza (UNIFOR).
- **What André does:** develops a mobile app in React Native, Expo and TypeScript that connects to exercise equipment over Bluetooth Low Energy (BLE) and displays heart rate, oxygen saturation and power output in real time, with charts drawn in Skia.
- He implemented the app's HTTP client with interceptor-based token refresh and a retry queue, so requests that fail because of an expired token are replayed automatically after the refresh.
- He also built multi-step form flows with schema validation, offline drafts and PDF report generation.

### Full Stack Development and Artificial Intelligence Intern — Laboratório Vortex (UNIFOR)

- **Period:** November 2025 – present, Fortaleza, Brazil.
- **Organization:** Laboratório Vortex, part of the Office of the Vice-Rector for Research (VRP) at the University of Fortaleza (UNIFOR).
- **REST API:** single-handedly designed and implemented a REST API in NestJS, TypeORM and PostgreSQL with a ports-and-adapters (hexagonal) architecture, 20 endpoints documented with OpenAPI, JWT authentication and role-based authorization.
- **Consensus algorithm:** modeled that API's consensus algorithm. When independent reviews of the same item converge, the system issues an automatic verdict; when they diverge, the item is escalated to arbitration. The agreement threshold is configurable per environment.
- **Delivery standards:** standardized deployment with a multi-stage Dockerfile running as a non-root user, environment-variable validation at startup and per-environment CORS.
- **Data analysis:** developed exploratory analyses and interactive dashboards in Python with pandas, Plotly and Dash over more than 6,000 records from heterogeneous sources, including entity normalization and more than 100 visualizations.
- **Campus Voyage PWA:** set up the foundation of a Progressive Web App in React, TypeScript and MUI for UNIFOR's Careers Fair (see the Campus Voyage section below).

## Highlighted résumé projects

### Online Judge (résumé summary)

- **What it is:** an automated code-judging platform, André's solo personal project, in development since December 2025.
- **Technologies:** NestJS, TypeScript, PostgreSQL, Docker, React and FastAPI.
- **Challenge:** to deepen his backend and software-architecture skills, André set himself a deliberately hard problem: safely running arbitrary code submitted by strangers, in many languages, without compromising server stability or giving access to the execution environment.
- **What he built:** all four layers alone — the NestJS API, the React interface, a FastAPI AI microservice and Docker Compose orchestration — with more than 390 commits since December 2025. The sandboxed runner uses Dockerode to create one ephemeral container per submission (128 MB of memory, one CPU core, a process cap against fork bombs, networking disabled), and source code is injected as a tar archive instead of shell interpolation, removing the command-injection surface. It supports 14 languages and 8 verdicts, uses a ports-and-adapters architecture covered by 41 unit tests, and includes an Ollama-based AI tutor and complexity analyzer, JWT with refresh tokens, password recovery by email and per-user rate limiting.
- **Result:** in load testing, the platform handled more than 500 concurrent submissions in interpreted languages and about 50 in compiled ones while keeping runs isolated.
- **More detail:** the Online Judge has its own full project file in this portfolio. Repository: https://github.com/andregarcia0412/online_judge

### Campus Voyage — PWA for UNIFOR's Careers Fair

- **What it is:** a Progressive Web App that guided visitors through UNIFOR's Careers Fair (Feira das Profissões), built by Laboratório Vortex.
- **André's role:** front-end developer in a team of four developers.
- **Period:** March 2026 – May 2026.
- **Technologies:** React, TypeScript and MUI.
- **Challenge:** UNIFOR's marketing team needed to organize the experience of hundreds of visitors at an event with dozens of simultaneous activities spread across the campus. The app had a hard deadline: it had to be ready when the fair opened.
- **What André built:**
  - the project's foundation — initial setup, theme, routing and the hooks shared by the whole team;
  - the activity listing, filterable by academic centre and by day, plus each visitor's personal schedule;
  - the logic that automatically disables activities as the event's time passes;
  - the interactive campus map, with drag, zoom and direct navigation from an activity to its location on the map.
- **Result:** delivered on time and used by visitors on both days of the event, 14 and 15 May 2026. Because it is a PWA, it worked like a phone app without a download: visitors browsed activities by academic centre, built a personal schedule, navigated the campus map and signed up for activities.

## Technical skills

- **Programming languages:** TypeScript, JavaScript, Python, Java, C, C++, Lua and SQL.
- **Front-end:** React, TanStack Query, Angular, MUI, Tailwind CSS, HTML, CSS and Vite.
- **Mobile:** React Native, Expo, EAS Build and Bluetooth Low Energy (BLE) integration.
- **Back-end:** NestJS, Spring Boot, FastAPI, Flask, REST APIs, TypeORM, JWT authentication and OpenAPI/Swagger documentation.
- **Data and visualization:** pandas, NumPy, Plotly, Dash, Matplotlib and Jupyter.
- **Artificial intelligence:** PyTorch, model training and computer vision.
- **LLMs and generative AI:** integrating and orchestrating LLMs (Anthropic Claude and Google Gemini) behind a single provider-agnostic interface that switches provider through configuration; structured outputs validated with Pydantic; multimodal PDF input; prompt engineering; retries and timeouts; orchestration with LangChain; ChromaDB as a vector store for retrieval-augmented generation (RAG); local models with Ollama.
- **Databases:** PostgreSQL, MySQL, SQL Server, MongoDB and Redis, plus ChromaDB as a vector database.
- **Architecture and quality:** hexagonal architecture (ports and adapters), unit testing with Jest, and schema validation with Zod, class-validator and Joi.
- **DevOps and tools:** Docker, Docker Compose, Git, GitHub, GitLab, Linux (Arch Linux and Linux Mint) and AWS S3.
- **Currently learning:** Rust and competitive programming.
- **Soft skills:** effective communication, proactivity, teamwork, adaptability and creativity.

## Education

- **Degree:** Bachelor's degree in Computer Science.
- **University:** University of Fortaleza (UNIFOR), Fortaleza, Ceará, Brazil.
- **Period:** February 2025 – December 2028 (expected graduation).
- **Overall GPA:** 9.8 out of 10.
- **Merit scholarships:** André received UNIFOR's Academic Merit Scholarship in three semesters: 2025.2, 2026.1 and 2026.2.

## Languages

- **Portuguese:** native speaker.
- **English:** C2 proficiency, certified by the ECPE (Examination for the Certificate of Proficiency in English).

## Publications

- **VIZU: A Mobile Hub Proposal for Computer Vision Models Applied to Healthcare** — André is a co-author. Presented at the Brazilian Congress of Biomedical Engineering (CBEB 2026), held in Fortaleza, Brazil, from 28 September to 2 October 2026.

## Certifications and awards

- **First place** at the Proenergia Summit 2026 hackathon (IEL Ceará), with the SinVision project, which has its own file in this portfolio.
- **Second place** at the Cafeína Week hackathon (3 Corações).
- **Academic Merit Scholarship** (UNIFOR) in the 2025.2, 2026.1 and 2026.2 semesters.
- **PyTorch for Deep Learning Bootcamp** (Udemy).
- **ECPE Level C2** — English proficiency certificate.
- **"Amigo Nota 10"** — UNIFOR's certified in-class peer tutor recognition, received in Algorithmic Logical Reasoning and in Prototype Experimentation.

## Academic and extracurricular activities

- **Teaching:** volunteer teaching assistant in Algorithmic Logical Reasoning at UNIFOR.
- **Talks:** presenter at the Colloquium of Technology Study Groups at UNIFOR.
- **Study groups and leagues:** Competitive Programming Group (GPC), including the 2026.1 semester within UNIFOR's Technology Study Groups (GET); Academic League of Robotics and Innovation (LARI).
- **Competitions:** Brazilian Informatics Olympiad (OBI), Game Jam Plus, HACKTUDO 2026 Hackathon (Digital Culture Festival), Siará Tech Summit 2026 Hackathon, and the Proenergia Summit 2026 hackathon (won).
- **Tech events:** Siará Tech Summit 2026, GitTogether (August 2026 edition), the Entrepreneur Fair and Siará Tech Summit 2025, and the Alura Dados_Python immersion.
- **Other:** Christus Idiomas Model United Nations (MUN) 2021.

## Links

- GitHub: https://github.com/andregarcia0412
- LinkedIn: https://www.linkedin.com/in/andre-garcia0412
- Online Judge repository: https://github.com/andregarcia0412/online_judge
