# EduHelper

EduHelper is an AI learning assistant for students. It supports learning from uploaded PDFs or notes, as well as starting a subject without any study material. It assesses a student's knowledge, suggests resources, creates a learning roadmap and tracks progress.

## Features

- **User accounts:** register and sign in with email and password; JWT-based sessions keep each student’s learning records private to their account.
- **Document-based learning:** upload searchable PDFs, TXT or Markdown files, generate notes and questions, and ask questions with source citations.
- **Diagnostic assessment:** take quizzes of 15 or 20 questions, review answers and identify weak topics.
- **Learning roadmap:** review, edit and approve a study plan. Mark topics as completed independently of quiz performance.
- **Resource discovery:** search for websites, tutorials, videos and learning tools using Tavily.
- **AI tutor:** select tools based on the question and student context, then explain concepts at the student's estimated level.
- **Progress tracking:** save topics, quiz history and chat history in SQLite.
- **Offline mode:** study Python, SQL, Machine Learning, DBMS, OOP and DSA with prepared chapter lessons, quizzes, roadmaps, resource links and extractive document retrieval without API keys.

## Screenshots

Screenshots from the current application, using a demo account and offline study data.

### Login

![EduHelper login page](docs/screenshots/login.png)

### Dashboard

![EduHelper dashboard](docs/screenshots/dashboard.png)

### Assessment results

![Diagnostic assessment results with topic analysis](docs/screenshots/assessment.png)

### Learning roadmap

![Learning roadmap with completed topics](docs/screenshots/roadmap.png)

## Architecture

```mermaid
flowchart TD
    UI[Student dashboard] --> API[FastAPI]
    API --> AUTH[JWT authentication]
    AUTH --> DB[(SQLite)]
    AUTH --> A[Assessment and roadmap]
    AUTH --> D[Document processing]
    AUTH --> T[Tutor router]
    AUTH --> S[Resource search]
    T --> D
    T --> S
    T --> M[Student profile]
    A --> L[LLM API]
    D --> L
    T --> L
    S --> W[Tavily API]
    A --> DB
    D --> DB
    T --> DB
    M --> DB
```

The router uses an LLM to select from four tools: student progress lookup, document retrieval, resource search and direct teaching. The Python backend executes the selected tools and passes their results to the tutor. MCQs are graded on the server using stored answer keys, while students approve their own roadmaps before saving them.

For document retrieval, PyMuPDF extracts text and preserves page numbers. Text is divided into overlapping chunks, then ranked using TF-IDF cosine similarity. A configured embedding model can also provide dense vectors for hybrid retrieval. Retrieved excerpts are supplied to the LLM along with source IDs.

## Tech stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI, Pydantic |
| LLM | OpenAI-compatible Chat Completions API |
| Document retrieval | PyMuPDF, scikit-learn TF-IDF; optional dense embeddings |
| Resource search | Tavily API |
| Database | SQLite |
| Authentication | PyJWT, scrypt password hashing, HTTP-only cookies |
| Testing and deployment | unittest, Docker, GitHub Actions |

## Getting started

Requires Python 3.11 or later.

```bash
git clone https://github.com/its-mayankch/EduHelper.git
cd EduHelper
python -m venv .venv
```

### Windows (PowerShell)

Run these commands from the `EduHelper` project folder. Activation is not required.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn eduhelper.main:app --reload
```

### macOS / Linux

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn eduhelper.main:app --reload
```

Open [localhost:8000](http://127.0.0.1:8000) and select **Create account**. Register using your name, email address, and a password of at least 12 characters.

Choose a subject under **Built-in courses** to start without API keys. Use **Study** to read a chapter, **Practice** to take a topic quiz, and the checkboxes to track completed topics. Sign in again to access your saved progress. Upload `examples/graph_notes.txt` to test document retrieval.

If updating an existing clone, run `git pull` and reinstall the requirements before restarting the server. Keep your existing `.env`. Older anonymous learning records remain in the local database but are not automatically assigned to an account.

### Authentication

Passwords are stored as salted scrypt hashes. Registration and login create a signed HS256 JWT stored in an HTTP-only, SameSite=Strict cookie. Tokens expire after 24 hours; logout revokes the active session on the server. Learning records are scoped to the signed-in account, and sign-in attempts are rate-limited.

| Endpoint | Purpose |
|---|---|
| `POST /api/auth/register` | Create an account |
| `POST /api/auth/login` | Sign in and start a JWT session |
| `GET /api/auth/me` | Check the current account |
| `POST /api/auth/logout` | Revoke the current session |

API documentation: [localhost:8000/docs](http://127.0.0.1:8000/docs).

A random signing key is generated and saved in SQLite for local use when `JWT_SECRET` is unset. For deployment, configure a strong random secret (at least 32 bytes) and enable `COOKIE_SECURE=true` with HTTPS. Do not publish the secret or database.

### API configuration

Copy `.env.example` to `.env` if it does not already exist. For example, use Gemini through its OpenAI-compatible endpoint:

```env
LLM_API_KEY=YOUR_GEMINI_API_KEY
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_MODEL=gemini-3.5-flash-lite
EMBEDDING_MODEL=
TAVILY_API_KEY=
```

An LLM key is required for custom quizzes, generated summaries and open-ended adaptive tutoring. The Gemini example uses an OpenAI-compatible endpoint; choose a model available to your account. Built-in lessons are fixed study material, not live AI responses. Tavily is optional for live resource discovery; dense embeddings are optional for hybrid retrieval. The configured model needs to support JSON-object responses. Restart the server after changing the configuration.

Keep credentials in `.env`, not in Git. Relevant excerpts and student prompts may be sent to the configured model provider; topic queries may be sent to Tavily.

### Docker

```bash
docker build -t eduhelper .
docker run --rm -p 8000:8000 --env-file .env -v eduhelper-data:/app/data eduhelper
```

For offline mode, omit `--env-file .env`.

## Project structure

```text
eduhelper/
├── main.py          # FastAPI routes
├── auth.py          # Registration, sign-in and JWT sessions
├── db.py            # SQLite schema and queries
├── llm.py           # LLM API client
├── rag.py           # Document extraction and retrieval
├── learning.py      # Assessment, roadmap and tutor tools
├── curriculum.py    # Built-in lessons, quizzes and resource links
├── demo.py          # DSA question bank
└── static/          # Frontend
examples/            # Sample lecture notes
tests/               # Backend and browser tests
docs/screenshots/    # Application screenshots
```

## Tests

```bash
python -m unittest discover -s tests -v
node --check eduhelper/static/app.js
```

The 11 backend tests cover registration, password hashing, JWT expiry and revocation, account isolation, quiz grading, roadmap persistence, PDF citations, offline mode and mocked LLM tool routing. GitHub Actions also runs a browser smoke test for registration, learning, sign-out and sign-in. Live API calls require separate testing with provider credentials.

To run the browser test locally:

```bash
pip install playwright
python -m playwright install chromium
python tests/browser_smoke.py
```

## Limitations and future work

- Add OCR for scanned PDFs and handwritten notes.
- Improve retrieval with reranking and evaluate answer quality against a reference dataset.
- Add email verification, password recovery, stronger distributed abuse prevention, monitoring and production deployment security before hosting a public instance.
- Expand the curated courses and topic matching; quiz scores are estimates, not proof of mastery.
- Search results are provider-ranked links; their quality is not independently evaluated.
