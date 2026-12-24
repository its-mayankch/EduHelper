# EduAgent — Agentic AI-Powered Adaptive Learning Platform

EduAgent is a student-first learning assistant that combines document retrieval, diagnostics, personalized roadmaps, resource discovery and adaptive AI tutoring. Instead of stopping at PDF Q&A, it maintains a learning profile and uses that state to guide the student's next step.

## What you can do

- **Topic-based learning:** enter a subject, take 15 or 20 basic-to-advanced MCQs, review correctness and identify weak subtopics.
- **Document-based learning:** upload searchable PDFs, TXT or Markdown notes; generate topic/chapter-focused notes, theoretical questions and quizzes; ask grounded questions with page references.
- **Personalized roadmaps:** review and edit an AI-proposed sequence before approving it, check off topics, and see progress persist across refreshes.
- **Progress and mastery:** completion is user-controlled; assessment-derived mastery is an independent, provisional estimate. Reassess individual topics.
- **Resources:** search for courses, videos, websites and tools via Tavily, with provider-returned URLs and snippets.
- **AI tutor:** uses a bounded LLM-driven router to select progress lookup, document retrieval, web search or direct teaching; it explains at the student's estimated level and stores conversation history.
- **Offline demo:** curated DSA quiz, roadmap, resource list and local extractive retrieval. It is not a simulated live LLM.

## Quick start

Python 3.11+ recommended (tested with 3.12). Clone or extract the repository, then run:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
uvicorn eduagent.main:app --reload
```

Open **http://127.0.0.1:8000**. No Node/npm frontend build is required. API docs: **http://127.0.0.1:8000/docs**.

Click **Try DSA demo** to explore the app without API keys. Upload `examples/graph_notes.txt` in Study Materials for an offline retrieval example.

## Enable AI and live resource search

Copy `.env.example` to `.env`, then edit the values locally. Never commit real credentials.

```dotenv
LLM_API_KEY=your_model_provider_key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
# Optional dense embeddings (must be supported by the same provider)
EMBEDDING_MODEL=
# Optional live web resource discovery
TAVILY_API_KEY=your_tavily_key
```

The model interface uses OpenAI-compatible Chat Completions and optional Embeddings endpoints; configure a compatible provider and model that supports JSON-object output. Verify availability, quota, cost and model identifiers with that provider. Restart the server after changing the environment.

If you enable the model, document excerpts and student prompts may be sent to the configured API. If you enable Tavily, topic queries are sent to it. Do not upload confidential documents. Without keys, unsupported AI features report that live AI is required rather than inventing content.

## Architecture

```mermaid
flowchart TD
    UI[Student dashboard] --> API[FastAPI]
    API --> A[Assessment service]
    API --> D[Document service]
    API --> P[Roadmap service]
    API --> S[Resource discovery]
    API --> T[Tutor orchestrator]
    A --> L[LLM API]
    D --> R[Page-aware vector retrieval]
    D --> L
    P --> L
    S --> W[Tavily search API]
    T --> Router[LLM tool router]
    Router --> R
    Router --> S
    Router --> M[Student profile lookup]
    Router --> L
    M --> DB[(SQLite)]
    R --> DB
    A --> DB
    P --> DB
    T --> DB
```

| Layer | Implementation |
|---|---|
| Interface | Responsive HTML, CSS, vanilla JavaScript |
| API | Python, FastAPI, Pydantic |
| Agent orchestration | Bounded, explicit LLM router with allowlisted tools |
| LLM | Configurable OpenAI-compatible HTTP API |
| RAG | PyMuPDF, overlapping word chunks, local TF-IDF cosine similarity; optional dense embedding API + hybrid score |
| Search | Tavily API; clearly labeled offline curated resources |
| Persistence | SQLite with relational tables and session ownership |
| Tests | Python unittest, FastAPI TestClient, mocked model calls |
| Packaging | Docker, GitHub Actions CI |

### How personalization works

1. Diagnostic questions are tagged with subtopic and difficulty. Model output is checked for format, option uniqueness, correct answer range and question count.
2. Answers are scored on the server; answer keys are not included in the initial quiz response.
3. The latest diagnostic updates an approximate beginner/intermediate/advanced label. Topic accuracy informs roadmap prompts and the tutor. A short quiz is not a validated measure of expertise.
4. The roadmap is reviewed by the student before saving. Users can tick topics off independently of their quiz score. Matching topics retain progress when a roadmap is updated.
5. The tutor reads the student's context, asks a model to choose allowlisted tools, executes the bounded plan, and passes source excerpts into the answer model. Tool names are displayed after the response.
6. Reassessment updates exact-name-matched roadmap topic estimates; quiz history is preserved.

### Document retrieval

1. Extract text and original PDF page numbers.
2. Split into ~220-word passages with 40-word overlap.
3. Store chunks with metadata and, optionally, dense vector embeddings.
4. Rank by sparse TF-IDF cosine similarity, or combine sparse and dense scores when available.
5. Send top excerpts as untrusted source data to the model; preserve source IDs and page numbers.
6. For a whole-document summary, sample passages from across the document. For chapter/topic requests, retrieve matching passages. The model is instructed to abstain when evidence is insufficient.

## Run tests

```bash
python -m unittest discover -s tests -v
node --check eduagent/static/app.js   # optional JS syntax test
```

The suite covers diagnostic grading and answer-key isolation, roadmap persistence, subject ownership, PDF citations, unrelated query handling, honest demo behavior, question validation, mocked LLM routing and static serving. Live third-party API quality and credentials must be tested using your own provider configuration.

## Run with Docker

```bash
docker build -t eduagent .
docker run --rm -p 8000:8000 --env-file .env -v eduagent-data:/app/data eduagent
```

For an offline container without a .env file, omit `--env-file .env`.

## Project structure

```text
EduAgent/
  eduagent/
    main.py          # API, session scoping, static app
    db.py            # SQLite schema and connections
    llm.py           # Provider boundary and structured output
    rag.py           # Text extraction, chunking, retrieval
    learning.py      # Assessment, planning, router and tools
    demo.py          # Curated offline learning content
    static/          # Responsive dashboard
  examples/
  tests/
  .github/workflows/
  .env.example
  requirements.txt
  Dockerfile
```

## MVP limitations and future improvements

- This is a local-first portfolio MVP, not a public multi-tenant production service. Browser sessions isolate data on a single instance; formal login, password/account recovery, encryption at rest, quotas and production monitoring are not implemented.
- Default retrieval is lexical; semantic embeddings require an embedding-capable provider and documents must be re-ingested after changing embedding models. Source excerpts can be incomplete and citations generated by the LLM still need review.
- Only text-readable PDFs and text files are supported; scanned/handwritten notes need OCR. Whole-document summaries sample chunks rather than exhaustively process every chapter.
- Validated MCQ format does not prove pedagogical correctness. Model-generated answer keys and source relevance should be evaluated against a labeled benchmark. Topic scores are based on limited evidence and exact-name topic matching.
- Search results are provider-ranked, not independently verified as quality-ranked courses. Resource URLs are not invented by the LLM; content snippets can be incomplete. Video resources are links, not automatically watched/transcribed.
- The bounded router is intentionally plain Python rather than LangGraph. Future extensions: explicit graph/checkpoint persistence, authentication, PostgreSQL, richer retrieval (reranking and hybrid vector store), OCR, spaced-repetition scheduling, assessment-quality benchmarks and resource verification.
- Integration with arbitrary LLM models and live search requires real API credentials and network access. Keep the app local until you add proper production security.

## Interview talking points

Explain why the agent is more than a RAG chatbot: it routes tasks, calls distinct tools, persists learning state, proposes editable plans and uses feedback to adapt. Discuss the separation between retrieval, model generation, deterministic grading, human approval and progress storage. Be clear about what the demo does and which external APIs are required.

## Publishing to GitHub

If you have GitHub CLI installed and authenticated, from the project directory:

```bash
git init -b main
git add .
git commit -m "Build EduAgent adaptive learning MVP"
gh auth login
gh repo create EduAgent --private --source=. --remote=origin --push
```

Choose your desired repository visibility in GitHub settings before sharing it in applications. Do not commit `.env`, data files or API keys.
