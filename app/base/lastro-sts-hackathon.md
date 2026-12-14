# Lastro — Hackathon STS 2026

## Quick facts

- **What it is:** an AI decision-support tool that helps an analyst decide whether a company's research and development (R&D) project qualifies for the tax incentives of Brazil's **Lei do Bem** (Law 11.196/2005), with a traceable source for every claim.
- **Event:** Hackathon STS 2026, at the Siará Tech Summit, Fortaleza, Ceará, Brazil, 7–9 October 2026. Challenge proposed by **Banco do Nordeste (BNB) / Hubine + SEBRAE**.
- **Team:** João Pedro Lima (front-end), **André Paiva Garcia (backend and AI pipeline)**, João Victor Barreto (backend, AI pipeline, front-end × back-end integration and final merge) and Guilherme Sales (AI pipeline). The high-fidelity visual design came from a partner designer's Figma.
- **Main technologies:** Python 3.13, FastAPI, MongoDB 8 (graph stored in `nodes`/`edges` collections), uv, Ollama with open LLMs (gpt-oss:120b, gpt-oss:20b and gemma4 31B), BM25 search, OpenAlex, Docker; React 19, TypeScript, Vite 8, Tailwind CSS 4, React Router 7, TanStack Query, React Flow; pytest, Vitest and Playwright; Vercel.
- **Live demo:** https://sts-hackathon.vercel.app
- **Repository:** https://github.com/andregarcia0412/sts-hackathon

## The problem

To use the Lei do Bem tax incentives, an R&D analyst must decide whether each project is real research and development or routine work, and must record **why**, in a way that holds up in an audit by the Ministry of Science and Technology (MCTI) or the tax authority (Receita Federal), possibly years later. Today this depends on external consultancy for each project, which brings:

- recurring cost;
- opinions that take days;
- criteria applied subjectively, so similar projects get different answers;
- decisions that are fragile in an audit, because the reasoning and the evidence are not recorded together.

The most important rule of the challenge: the tool must **support** the analyst's decision, not replace it.

## What Lastro does

Lastro ("Apoio à decisão na Lei do Bem") reads a project's document package (dossier, technical record, activities, method, measurements, results, timeline, configuration and a technical interview) and evaluates the **five R&D criteria of the Frascati Manual** (the OECD's reference for defining R&D):

| Criterion | Evidence searched in the web | Evidence searched in the documents |
|---|---|---|
| Novelty | yes | yes |
| Creativity | yes | yes |
| Uncertainty | yes | yes |
| Systematic approach | — | yes |
| Transferability / reproducibility | — | yes |

It then **suggests** one of four classes, each with what the analyst needs to act:

- **Eligible** — evidence per criterion.
- **Eligible with reservations** — what is supported, the limitation and the missing evidence.
- **Not eligible** — the reason, with the passage that proves it.
- **Insufficient evidence** — the missing link and what to ask the project team.

Every claim points to the **literal passage** of the document that supports it. The analyst navigates the tree criterion → rule → evidence, challenges what they disagree with and records the final decision. The output is a **PDF report** and a CSV/JSON in the official 27-column format.

## How it works

The backend runs a pipeline with fixed stages, in the background, for each analysis:

1. **Deterministic extraction.** Files (PDF, CSV, XLSX, Markdown, JSON) are recognised by their **content**, not their name, and split into fragments with stable ids, which are the unit of citation. No number goes through text generation. An LLM is used only as a fallback for files that could not be recognised. Takes about 3 seconds per project.
2. **Code checks (CHK).** Eight deterministic checks, without AI and with zero tokens: recalculating results from the raw measurements, checking the timeline, versions without tests, failures, product configuration, unexecuted scope, divergences between the interview and the written record, and research questions that already name the known solution. When the interview and the record disagree, the record prevails because it is the primary, versioned source.
3. **Agents per criterion.** A versioned catalogue of **66 rules**, derived from the Frascati Manual, the MCTI's Lei do Bem guide and historical cases. For each criterion, a **document sub-agent** labels the relevant fragments as positive or negative evidence, and a **web sub-agent** searches the state of the art (scientific articles on OpenAlex, patents, market and technical documentation). Only sources published **before the project started** count as state of the art, and web queries are **sanitised** so they never include the project's name, team or numbers.
4. **Judge and gates in code.** An LLM judge reads only the evidence of each criterion and returns its state using the exact vocabulary of the official answer key. Rules in code then close the result: catalogue gates, a requirement of numeric records for positive states, and a **coherence gate** that asks the judge to decide again when the state contradicts the evidence score, or sends the criterion to human review. The class comes from the vector of criterion states, not from an average. An alternative judge mode answers closed questions about facts, and a decision table in code turns the answers into the state.
5. **Evidence graph and report.** Everything is stored as a graph in MongoDB (`nodes` and `edges` collections, traversed with `$graphLookup`), so the path from the suggested class down to the literal passage is navigable. The report is built from the graph and passes a numbers gate: no number appears in the generated text unless it is in the record.

### Guiding principles (enforced in code)

1. The system suggests, the analyst decides. The machine's suggestion and the human decision are separate records, and neither is ever overwritten.
2. Every claim has a source; a citation whose text does not exist word for word in the source is discarded.
3. The LLM labels and extracts, it never rewrites; numbers are copied from the record and recalculated by code.
4. Empty is not zero: a rule without evidence is left out of the average.
5. Interview statements are context, not evidence.
6. Divergences are recorded, never resolved silently.
7. Confidentiality in web searches.
8. External content is data, not instructions (defence against prompt injection in PDFs and web pages).
9. Cut-off date for the state of the art.
10. Nothing is overwritten: the original package is immutable (stored in GridFS with a SHA-256 hash) and re-analysis creates a new version.
11. Reproducibility: temperature 0, cached searches, and each analysis records file hashes, the model used per role, prompt hashes and the catalogue version.

### AI assistant

A chatbot answers **only** from the nodes of the evidence graph, the rule catalogue and a **BM25** search over the regulatory PDFs (Law 11.196, Decree 5.798, MCTI Ordinance 9.563/2025, the Frascati Manual and MCTI guides). It explains and cites, but never gives a verdict. In the interface it can also run in "debate" mode when the analyst challenges a point.

## The analyst interface (front-end)

Built in React 19 following the high-fidelity Figma, with BNB's visual identity.

- **Login:** each analyst sees only their own projects.
- **Projects queue:** cards by status, search and filters (weakest criterion, decision, period).
- **New project:** upload of files or entire folders, with per-file progress and consent for web search.
- **Evidence tree:** criteria in an accordion plus an interactive graph (React Flow) Criterion → Rule → Evidence. The analyst scores each rule with a mandatory justification and confirms or discards evidence. The selected node is kept in the URL, so a link can point to a specific piece of evidence.
- **Challenge and re-analysis:** a "Question" button on any node opens the assistant in debate mode; the challenge is recorded, a re-analysis can be requested, and the result comes back as accepted (new version) or reading kept.
- **Decision document:** summary, open issues (divergences, limits, gaps), details, the four classes, the decision trail and export to PDF or CSV.
- **Three data sources selected by one environment variable:** `mock` (fictional projects, for UI design), `static` (real pipeline results exported from MongoDB, for an offline demo) and `api` (everything live: JWT login, upload, background pipeline with status polling, decisions and chatbot). If the backend is unavailable, the interface falls back to the mocks and always shows where the data comes from.
- Authentication with JWT access (15 minutes) and refresh (7 days) tokens and argon2 password hashing.

## Measured results

From a full pipeline run on 10 historical cases with an official answer key (9 October 2026):

| Metric | Value |
|---|---|
| False "eligible" suggestions | **0 in every measured run** (the system never suggested Eligible for a project that was not) |
| Evidence with a cited source | 100% |
| Time per report | about 5–7 minutes (median) |
| Cost per report (Ollama per-token prices) | about US$ 0.045 (≈ R$ 0.22) |

In the run over the 20 blind cases of the challenge, the gates **discarded 162 citations invented by the model**, set aside **146 sources published after the project started**, and recorded the divergences between interviews and written records. Each of the 721 pieces of evidence had a cited source.

## Testing and engineering

- Backend: about 380 pytest tests, plus a custom **benchmark** against the official answer key (class, state per criterion, Cohen's kappa, false eligibles, time and tokens) and a cheap "re-judge" mode that re-runs only the judge over saved evidence.
- Front-end: Vitest unit tests and Playwright end-to-end journeys (first analysis to PDF, challenge and re-analysis, upload, queue triage, keyboard-only use and mobile); a test fails if the page logs a console error.
- Work was organised with written specs and plans before code, which let three people work in parallel and merge on the last day.
- Deployment: backend in a Docker image (uv + Python 3.13), front-end on Vercel, MongoDB 8, LLMs via Ollama Cloud (switching to a local Ollama is only a configuration change, for full confidentiality).

## Skills demonstrated

LLM pipelines with multiple agents, grounded generation with citation checks, deterministic validation around LLMs, evidence graphs in MongoDB, retrieval with BM25, prompt-injection defence, benchmarking against ground truth, FastAPI backend, React front-end with graph visualisation, end-to-end testing, Docker and Vercel deployment, and teamwork under hackathon pressure.

## Links

- Live demo: https://sts-hackathon.vercel.app
- Repository: https://github.com/andregarcia0412/sts-hackathon
