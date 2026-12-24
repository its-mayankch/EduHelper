# EduHelper

EduHelper is an AI learning assistant for students. It supports learning from uploaded PDFs or notes, as well as starting a subject without any study material. It assesses a student's knowledge, suggests resources, creates a learning roadmap and tracks progress.

## Features

- **Document-based learning:** upload searchable PDFs, TXT or Markdown files, generate notes and questions, and ask questions with source citations.
- **Diagnostic assessment:** take quizzes of 15 or 20 questions, review answers and identify weak topics.
- **Learning roadmap:** review, edit and approve a study plan. Mark topics as completed independently of quiz performance.
- **Resource discovery:** search for websites, tutorials, videos and learning tools using Tavily.
- **AI tutor:** select tools based on the question and student context, then explain concepts at the student's estimated level.
- **Progress tracking:** save topics, quiz history and chat history in SQLite.
- **Offline mode:** study Python, SQL, Machine Learning, DBMS, OOP and DSA with prepared chapter lessons, quizzes, roadmaps, resource links and extractive document retrieval without API keys.

## Screenshots

The following screenshots show the offline DSA demo with sample quiz results and progress.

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
    API --> A[Assessment and roadmap]
    API --> D[Document processing]
    API --> T[Tutor router]
    API --> S[Resource search]
    T --> D
    T --> S
    T --> M[Student profile]
    A --> L[LLM API]
    D --> L
    T --> L
    S --> W[Tavily API]
    A --> DB[(SQLite)]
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
| Testing and deployment | unittest, Docker, GitHub Actions |

## Getting started

Requires Python 3.11 or later.

```bash
git clone https://github.com/its-mayankch/EduHelper.git
cd EduHelper
python -m venv .venv
```

Activate the virtual environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
python -m uvicorn eduhelper.main:app --reload
```

Open [localhost:8000](http://127.0.0.1:8000). API documentation is at [localhost:8000/docs](http://127.0.0.1:8000/docs).

Choose a course under **Built-in courses** (or enter its name when adding a subject). Its learning roadmap is ready to use immediately. Choose **Study** for a prepared lesson or **Practice** for chapter questions, and tick completed topics. Subject-wide assessments have up to 20 questions; chapter quizzes use the available question bank. Existing subjects retain their saved progress. If a built-in subject has no roadmap yet, generate and approve its built-in plan. Upload `examples/graph_notes.txt` to test document retrieval.

### API configuration

Copy `.env.example` to `.env`, then set your provider credentials:

```env
LLM_API_KEY=
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=
TAVILY_API_KEY=
```

An LLM key is required for custom quizzes, generated summaries and open-ended adaptive tutoring. Built-in lessons are fixed study material, not live AI responses. Tavily is optional for live resource discovery; dense embeddings are optional for hybrid retrieval. The configured model needs to support JSON-object responses. Restart the server after changing the configuration.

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

Backend tests cover quiz grading, roadmap persistence, PDF citations, session isolation, offline mode and mocked LLM tool routing. GitHub Actions also runs a browser smoke test for the offline workflow. Live API calls require separate testing with provider credentials.

To run the browser test locally:

```bash
pip install playwright
python -m playwright install chromium
python tests/browser_smoke.py
```

## Limitations and future work

- Add OCR for scanned PDFs and handwritten notes.
- Improve retrieval with reranking and evaluate answer quality against a reference dataset.
- Add authentication, stronger data isolation, rate limits and deployment security before hosting a public instance.
- Expand the curated courses and topic matching; quiz scores are estimates, not proof of mastery.
- Search results are provider-ranked links; their quality is not independently evaluated.
