# QuizForge Six-Minute Workshop Demo

Use synthetic/public DBMS content only. Replace any `<URL>` below with the
actual verified Streamlit URL. Do not show `.env`, deployment secrets, API
keys, repository history, or terminal environment-variable output.

## Timed run of show

| Time | Section | Speaker |
|---|---|---|
| 0:00-0:30 | Scope and architecture | Team Lead |
| 0:30-1:15 | Streamlit workflow | Frontend & Documentation |
| 1:15-2:15 | AI, RAG, and tools | AI/Prompt Engineer |
| 2:15-3:30 | Backend and SQLite | Backend & Database |
| 3:30-4:15 | API and test evidence | Testing |
| 4:15-5:15 | Live end-to-end walkthrough | Team Lead or presenter |
| 5:15-6:00 | Limits, fallback, and close | Team Lead and Testing |

## 0:00-0:30 — Team Lead: scope and architecture

"QuizForge is an MVP for DBMS study questions and 10-question practice quizzes.
The Streamlit interface calls shared backend functions. The AI assistant uses
local document retrieval and one registered quiz-generation tool. Backend and
database code validate, store, and score attempts; FastAPI exposes the shared
operations for local workshop testing."

Point to Streamlit, `backend.py`, `db.py`, `api.py`, `rag.py`, and `ai.py`.
Say that FastAPI is not automatically public because Streamlit Community Cloud
hosts the Streamlit UI, not the FastAPI service.

## 0:30-1:15 — Frontend & Documentation: Streamlit workflow

"The app has a study-question tab and a DBMS quiz tab. The interface asks for
answers and does not calculate an authoritative score or reveal the answer key
before submission."

Open the verified Streamlit URL or local app. Show the study question, topic,
and optional pasted-notes inputs. Do not enter personal or sensitive data.

## 1:15-2:15 — AI/Prompt Engineer: AI, RAG, and tools

"Retrieved passages are passed as untrusted context. The answer flow keeps source
labels tied to retrieved passages, and quiz generation is limited to one
`generate_dbms_quiz` tool."

Explain that the tool creates and saves a 10-question quiz only for an explicit
quiz request. Correct options and explanations are model/internal data and must
remain hidden in the pre-submission tool result.

If live AI is available, enter a synthetic topic such as `SQL joins`. If live
AI is unavailable or the configured provider reports an error, do not hide or
invent the failure; use the fallback in this script.

## 2:15-3:30 — Backend and SQLite: validation and persistence

"The backend is the shared source of truth. It validates the topic and complete
quiz, parameterizes SQLite values, saves an attempt and questions in a
transaction, validates submitted question IDs/options, and calculates the score."

Show that answer keys are stored server-side but omitted from the pre-submission
question response. Explain that SQLite foreign keys and unique attempt/question
constraints protect the stored attempt. State that Cloud storage may be
ephemeral; permanent persistence is not guaranteed.

## 3:30-4:15 — Testing: API and evidence

"FastAPI is a thin route layer: it validates HTTP requests and delegates to the
shared backend. Expected cases include 201 for creation, 422 for invalid input,
404 for unknown attempts, and 409 for repeat submission."

If FastAPI is running locally, open `/docs` and show only synthetic sample
values. Do not claim FastAPI is publicly deployed. Mention that key/API
failures should appear as safe configuration/service errors, not traceback or
key output.

## 4:15-5:15 — live walkthrough

Use synthetic/public DBMS data:

1. Open the app.
2. Ask a supported DBMS question.
3. Generate a quiz on `SQL joins`.
4. Confirm 10 questions and four options.
5. Answer the questions.
6. Submit and show the backend score, percentage, weak areas, review, and chart.
7. Reopen or fetch the attempt if the UI has that workflow.

Do not read a correct-answer key before submission. Do not paste or display a
key in terminal output or the browser.

## 5:15-6:00 — limitations and close

Testing should close with:

"We tested validation, persistence, key safety, SQL parameterization, answer-key
visibility, and API status mapping with available local/mocked evidence.
Generated questions should be reviewed for educational accuracy. AI and local
storage availability are the main limitations."

Team Lead closes:

"The MVP demonstrates a reusable backend and UI/API boundaries. FastAPI is
local for this workshop unless separately deployed. SQLite persistence should
not be described as permanent on ephemeral hosting."

## AI-unavailable fallback

If live AI is unavailable:

1. State that live AI is unavailable; do not invent a successful generation.
2. Show the app's safe configuration/service error.
3. Show previously saved SQLite data or synthetic fixture-backed backend tests,
   if available.
4. Demonstrate a complete known-good backend submission and result using test
   data.
5. Explain that RAG, backend, schema, chart, and API code can still be reviewed
   independently of live AI.

Do not print the key or substitute mock success as a live-AI pass.

## Optional local AI smoke commands

Run only with a valid local provider key and from the project environment:

```powershell
.\.venv\Scripts\python.exe -c "from ai import ask_ai; print(ask_ai('Generate a 10-question DBMS quiz on SQL joins')); print(ask_ai('Explain primary keys'))"
```

The tool result should not contain correct options or explanations before
submission. Do not run or print a pasted-notes value containing sensitive or
real personal data.

For a notes-only smoke check, use synthetic text:

```powershell
.\.venv\Scripts\python.exe -c "from ai import ask_ai; print(ask_ai('Create a quiz from my pasted notes.', 'Synthetic study note: normalization reduces redundant data.'))"
```

These commands can create SQLite attempts. Delete or isolate test database data
before recording a clean public demo.

## Rehearsal checklist

- [ ] Confirm the app URL or local command before the rehearsal.
- [ ] Confirm 10 questions appear and options are four-valued.
- [ ] Confirm correct options/explanations are hidden before submission.
- [ ] Complete the quiz and compare UI score/review/chart with backend result.
- [ ] Run FastAPI `/docs` locally if FastAPI is available.
- [ ] Prepare the AI-unavailable fallback.
- [ ] Each member rehearses one code-area explanation.
- [ ] Search terminal/browser/repository output for visible secrets.
- [ ] State local SQLite and public hosting limitations honestly.
