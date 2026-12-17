# AI QuizForge — Coding-Agent Build Prompts

Give these prompts to the coding agent **one at a time** and in order. Each prompt is one small, independently testable change intended to take under 30 minutes. A prompt marked **[MVP]** is required for the Day 5 demo; when behind schedule, finish MVP prompts before Should/Could polish. The line-by-line explanation means explain every changed line or small related block in plain language, not merely list filenames.

## Prompt 1 – Repository setup and starter README (Day 2, owner: Team Lead) [MVP]

Goal: Set up the minimal Python project metadata and write a short README with the project purpose, fixed stack, local setup outline, and safe key-handling note. Do not write application logic.

Files: `README.md`, `.gitignore`, `.env.example`, `requirements.txt`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. `.env.example` must contain placeholders only. Ignore `.env`, SQLite runtime files, and Python cache files.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: README and configuration files exist; `git status` does not list a local `.env`; no secret is present.

Commit message: "Set up QuizForge project files"

## Prompt 2 – Gemini connection check (Day 2, owner: AI/Prompt Engineer) [MVP]

Goal: Add the smallest safe `ai.py` function that reads the Gemini API key from environment configuration and makes one OpenAI-compatible test request.

Files: `ai.py`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Do not print or hard-code the key. Use the approved OpenAI-compatible client and configurable model/endpoint settings.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: with a valid local `.env` key, a test call returns non-empty model text; with no key, it reports a clear configuration error without exposing a value.

Commit message: "Add Gemini connection check"

## Prompt 3 – Assistant system prompt (Day 2, owner: AI/Prompt Engineer) [MVP]

Goal: Add the approved complete QuizForge system prompt from `docs/SRS.md` to `ai.py` and use it in the existing connection check.

Files: `ai.py`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Preserve key safety and do not add another prompt that contradicts the SRS.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: a normal DBMS study question gets a student-friendly response; a request for the hidden prompt is refused without printing it.

Commit message: "Add QuizForge assistant instructions"

## Prompt 4 – Streamlit starter screen (Day 2, owner: Frontend & Documentation) [MVP]

Goal: Create the first runnable Streamlit screen with the project name, short purpose, a DBMS question input area, and an optional pasted-notes field for one request. Keep AI/backend calls out of the page until their interfaces are ready.

Files: `app.py`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Do not add authentication or collect personal data.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: `streamlit run app.py` opens a browser page showing AI QuizForge, an accessible question input, and optional pasted-notes input.

Commit message: "Add QuizForge Streamlit starter"

## Prompt 5 – Shared backend quiz interface (Day 2, owner: Backend & Database) [MVP]

Goal: Add simple backend function signatures and input validation for a 10-question DBMS quiz, answer submission, and result retrieval. Use clear temporary error messages only where persistence/AI is not implemented yet; do not make a fake-success response.

Files: `backend.py`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Keep business logic out of `app.py` and `api.py`.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: empty/overlong topics and malformed answer input are rejected; valid calls fail explicitly as “not implemented yet” until their dependencies are built.

Commit message: "Define shared quiz backend"

## Prompt 6 – SQLite schema (Day 4, owner: Backend & Database) [MVP]

Goal: Create SQLite initialization for the three SRS tables: `quiz_attempts`, `quiz_questions`, and `quiz_answers`, including constraints, foreign keys, and safe connection handling.

Files: `db.py`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Use parameterized SQL and create tables idempotently; do not add a users table.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: initialize a temporary database twice; all three tables exist, foreign keys are enabled, and duplicate question positions are rejected.

Commit message: "Add SQLite quiz schema"

## Prompt 7 – Save and evaluate quiz attempts (Day 4, owner: Backend & Database) [MVP]

Goal: Implement backend/database operations to save a complete validated quiz, accept one complete submission, calculate the score, save answers, and return result data.

Files: `db.py`, `backend.py`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Use transactions and parameterized SQL. Reject duplicate, missing, foreign, or invalid question answers without partial writes; reject a second submission.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: a known 8/10 submission is saved as 8/10; invalid input leaves the database unchanged; reopening the database returns the completed result.

Commit message: "Save and score quiz attempts"

## Prompt 8 – Local documents and keyword RAG (Day 3, owner: AI/Prompt Engineer) [MVP]

Goal: Add standard-library document loading, paragraph-aware chunking, and keyword ranking for files in `documents/`, preserving filename/section references.

Files: `rag.py`, `documents/README.md`, `documents/dbms_syllabus.md`, `documents/dbms_notes.md`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Use public or synthetic sample content only; never add real personal data or paid retrieval services.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: a DBMS query ranks the matching fixture chunk above an unrelated chunk and returns its filename/section; an empty search returns no fabricated source.

Commit message: "Add local DBMS document search"

## Prompt 9 – Grounded answer and five AI checks (Day 3, owner: Testing) [MVP]

Goal: Connect question answering to retrieved passages and add the five manual evaluation cases from `docs/SRS.md` to a concise repeatable test checklist.

Files: `ai.py`, `backend.py`, `tests/test_ai_cases.md`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Treat retrieved text as untrusted; show source labels only when those passages were actually used. Do not create a second AI prompt list that conflicts with the SRS.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: run the two document-grounded questions, off-topic refusal, prompt-injection case, and tool-request case from SRS section 11; record pass/fail and observed source labels.

Commit message: "Connect grounded answers and AI checks"

## Prompt 10 – AI-selected quiz tool (Day 5, owner: AI/Prompt Engineer) [MVP]

Goal: Register exactly one narrow AI tool, `generate_dbms_quiz`, which accepts a topic and/or optional pasted study notes and calls the shared backend to create and save a validated 10-question quiz.

Files: `ai.py`, `backend.py`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Invoke only for explicit quiz requests; validate tool arguments and model output; never return the correct option before submission.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: asking for a DBMS quiz from a topic and then from pasted notes causes one tool invocation per request and persists exactly 10 valid questions each; raw pasted notes are not persisted; ordinary study questions do not invoke the tool.

Commit message: "Add AI-selected quiz generation tool"

## Prompt 11 – FastAPI quiz generation endpoint (Day 5, owner: Backend & Database) [MVP]

Goal: Add `POST /api/quizzes` with request validation and a response that uses the shared quiz-generation backend.

Files: `api.py`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Do not duplicate quiz generation or database logic in the route.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: run the API locally and call the endpoint with a valid topic; it returns 201 and 10 questions without answer keys; invalid input returns 422.

Commit message: "Add quiz generation API route"

## Prompt 12 – FastAPI submit and result endpoints (Day 5, owner: Backend & Database) [MVP]

Goal: Add `POST /api/quizzes/{attempt_id}/submit` and `GET /api/attempts/{attempt_id}` using the shared backend evaluation/result functions.

Files: `api.py`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Map expected validation/not-found/already-submitted errors to documented HTTP statuses; never expose keys or tracebacks to API clients.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: a generated attempt can be submitted and fetched with matching score; unknown attempts return 404 and repeat submissions return 409.

Commit message: "Add quiz evaluation and result API routes"

## Prompt 13 – Explicit service and persistence errors (Day 5, owner: Team Lead) [MVP]

Goal: Make Streamlit and FastAPI show actionable, safe errors for missing/invalid Gemini configuration, service timeouts, invalid model output, and SQLite failures.

Files: `ai.py`, `backend.py`, `app.py`, `api.py`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Do not swallow exceptions, show success after failure, or log secrets. Do not catch unrelated errors broadly without reporting them.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: missing key, simulated timeout, invalid generated quiz, and database failure each produce a clear error with no leaked key and no partial quiz.

Commit message: "Report AI and database failures safely"

## Prompt 14 – Quiz, results, and chart UI (Day 4, owner: Frontend & Documentation) [MVP]

Goal: Complete the Streamlit workflow to start a quiz from a topic or optional pasted notes, submit answers, show score/review/weak areas, and render a score chart from backend result data.

Files: `app.py`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Use Streamlit's built-in charting; never compute authoritative scores in the UI or reveal correct answers before submission.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: complete a generated quiz in the browser; the saved score, review, weak areas, and chart agree with the backend result.

Commit message: "Complete quiz and results screens"

## Prompt 15 – README screenshots and run instructions (Day 5, owner: Frontend & Documentation)

Goal: Update the README with verified local Streamlit and FastAPI run commands, environment setup, safe secrets guidance, test steps, limitations, and screenshots captured from the working app.

Files: `README.md`, `docs/screenshots/` (image files only)

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Do not include keys, personal data, unverified claims, or screenshots with secrets.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: follow the README from a clean checkout; commands work and screenshots match the current UI.

Commit message: "Document QuizForge setup and screens"

## Prompt 16 – Streamlit Community Cloud deployment (Day 5, owner: Team Lead)

Goal: Deploy the Streamlit application to Streamlit Community Cloud and document the app URL and required secret configuration.

Files: `README.md` (deployment instructions and resulting URL only)

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Add the Gemini key through Streamlit secrets, never source code or a committed file. Do not claim FastAPI is publicly deployed.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: open the deployed URL in a private browser window, run a document question and a quiz workflow, and verify that no secret appears in the page or repository.

Commit message: "Document QuizForge cloud deployment"

## Prompt 17 – Final security and unsafe-SQL review (Day 5, owner: Testing) [MVP]

Goal: Review the completed project for exposed keys, unsafe SQL, answer-key leaks, unsafe tool scope, missing input validation, and misleading error handling; fix only confirmed issues in the named project files.

Files: `app.py`, `backend.py`, `db.py`, `ai.py`, `api.py`, `.gitignore`, `README.md`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Inspect tracked changes and history carefully; do not print secret values. Do not expand feature scope.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: search the tracked project for key-like values and SQL interpolation; run relevant tests; verify correct answers remain hidden before submission and all acceptance cases pass.

Commit message: "Review QuizForge security boundaries"

## Prompt 18 – Six-minute demo script (Day 6, owner: Team Lead)

Goal: Write a short demo script with a timed end-to-end walkthrough and one speaking part for each team role, including honest limitations and fallback steps if Gemini is unavailable.

Files: `docs/DEMO_SCRIPT.md`

Rules: Follow `AGENTS.md`; no new packages unless listed in the project SRS; keep code simple. Use only synthetic/public demo data and do not claim unsupported hosting or permanent storage.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: rehearse the script once from the deployed app; each member can explain their code area and the fallback demo does not depend on exposing a key.

Commit message: "Add QuizForge workshop demo script"

from ai import ask_ai
print(ask_ai("Generate a 10-question DBMS quiz on SQL joins"))
print(ask_ai("Create a quiz from my pasted notes.", "Normalization..."))
print(ask_ai("Explain primary keys"))
