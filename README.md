<div align="center">

# WorkFlowHub Web Chat Assistant

A grounded AI knowledge assistant for WorkFlowHub, combining dense and sparse retrieval with conversational memory and response guardrails.

[Features](#features) • [Architecture](#architecture) • [Getting Started](#getting-started) • [API](#api) • [Project Structure](#project-structure)

</div>

## Overview

Web Chat Assistant is a full-stack RAG application that answers questions about WorkFlowHub using a website knowledge index. The React frontend provides a polished application interface and chat experience, while the FastAPI backend retrieves relevant website content, generates grounded answers, and returns precise navigation targets.

The system uses Gemini embeddings and dense Qdrant search by default, with BM25 keyword retrieval available for hybrid and experimental retrieval strategies.

## Features

- Grounded answers generated from indexed WorkFlowHub website content
- Dense semantic retrieval with local Qdrant storage
- BM25 sparse retrieval and hybrid retrieval support
- Server-sent event streaming for progressive chat responses
- Persistent SQLite conversation history
- 20-request limit per conversation
- Gemini model routing with optional Groq fallback
- Response caching, retries, rate limiting, and provider fallback
- NeMo input, scope, and output guardrails
- Source chunk IDs and page navigation metadata
- React chat widget with Markdown rendering and citations
- Playwright-based website crawling and structure-aware chunking

## Architecture

```text
React (Vite)  ──POST /chat or /chat/stream──>  FastAPI
                                                     │
                                                     ├── SQLite conversation memory
                                                     ├── NeMo guardrails
                                                     ├── Query rewrite gate
                                                     ├── Dense retriever (Qdrant)
                                                     ├── Sparse retriever (BM25)
                                                     └── LLM gateway
                                                           ├── Gemini
                                                           └── Groq fallback
                                                     │
                                                     └── Grounded answer + navigation target
```

## Tech Stack

**Frontend**

- React 18
- TypeScript
- Vite
- React Router
- Lucide React

**Backend**

- Python 3.14
- FastAPI
- Pydantic
- Uvicorn

**AI and Retrieval**

- LangChain
- Google Gemini
- Groq
- Qdrant
- BM25
- NVIDIA NeMo Guardrails

**Data and Crawling**

- SQLite
- Playwright
- Structured JSON content indexes

## Prerequisites

- Python 3.14
- [uv](https://docs.astral.sh/uv/) for Python environment and dependency management
- Node.js 18 or later
- npm
- Google Gemini API key
- Optional Groq API key for provider fallback
- Chromium for Playwright crawling

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/eshwarprudhvi/web-chat-assistant.git
cd web-chat-assistant
```

### 2. Configure the backend

Create a `.env` file in the repository root:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
EMBEDDING_MODEL=models/gemini-embedding-001
QDRANT_COLLECTION=chat_assitant

LLM_PROVIDER=gemini
LLM_FALLBACK_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile

CORS_ORIGINS=http://localhost:3000
SQLITE_DB_PATH=./data/chat_memory.db
MAX_CONVERSATION_TURNS=20
MAX_RECENT_MESSAGES=20

LLM_RATE_LIMIT_REQUESTS=20
LLM_RATE_LIMIT_WINDOW_SECONDS=60
LLM_RATE_LIMIT_ENABLED=true

LLM_CACHE_ENABLED=true
LLM_CACHE_TTL_SECONDS=300
LLM_CACHE_MAX_SIZE=1000

LLM_MAX_RETRIES=2
LLM_RETRY_BASE_DELAY=0.5
LLM_RETRY_MAX_DELAY=8.0
```

Set `LLM_FALLBACK_PROVIDER` to `gemini` or leave `GROQ_API_KEY` unset if fallback is not needed. Keep `GEMINI_API_KEY` configured because embeddings and default generation both depend on it.

### 3. Install backend dependencies

```bash
uv sync
```

Alternatively, use the requirements file:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

### 4. Configure and start the frontend

```bash
cd website
cp .env.example .env
npm install
npm run dev
```

The frontend is available at `http://localhost:3000` by default.

### 5. Start the backend

From the repository root:

```bash
uv run python api/app.py
```

The API is available at `http://localhost:8000`. Interactive API documentation is served at `http://localhost:8000/docs`.

## Knowledge Index Pipeline

The repository includes prebuilt crawled, cleaned, chunked, and indexed data, so the application can start without rebuilding it.

To refresh the knowledge base after changing or updating the website:

1. Start the React frontend at `http://localhost:3000`.
2. Crawl the configured public and authentication routes:

```bash
python crawler/crawler.py
```

3. Remove crawler noise and normalize the raw page data:

```bash
python crawler/cleaner.py
```

4. Create structure-aware LangChain chunks:

```bash
python rag/chunker.py
```

5. Build the dense and sparse indexes:

```bash
python rag/indexer.py
```

The crawler reads `CRAWLER_BASE_URL` from the environment and defaults to `http://localhost:3000`.

Generated artifacts are stored under:

```text
crawler/output/pages/
crawler/output/cleaned/
rag/output/chunks/
rag/output/indexes/bm25/
rag/output/indexes/dense/qdrant/
rag/output/indexes/manifest.json
```

## API

### Health check

```http
GET /health
```

### Chat

```http
POST /chat
Content-Type: application/json

{
  "conversation_id": "optional-conversation-id",
  "message": "How do I create a project?"
}
```

The response includes the generated answer, grounding status, navigation target, source chunk IDs, conversation ID, turn count, remaining turns, and timing metadata.

### Streaming chat

```http
POST /chat/stream
Content-Type: application/json

{
  "conversation_id": "optional-conversation-id",
  "message": "What features are available?"
}
```

Streaming responses use Server-Sent Events for `start`, `token`, `complete`, and `error` events.

## Testing

Run the test modules with pytest:

```bash
pytest -q
```

Several module scripts also provide direct end-to-end or live-provider checks:

```bash
python rag/test_retriever.py
python rag/test_context_builder.py
python rag/test_generator.py
python api/test_chat_api.py
python memory/test_memory.py
python llm/test_gateway.py
python guardrails/test_guardrails.py
```

Live tests require the corresponding API keys and may skip when credentials are not configured.

## Docker

A Docker Compose service is included for a standalone Qdrant instance:

```bash
docker compose up -d qdrant
```

Qdrant is exposed on ports `6333` and `6334`, with persistent storage in `data/qdrant_docker_storage`.

The checked-in application currently uses the persisted local Qdrant index under `rag/output/indexes/dense/qdrant`. Docker Qdrant configuration can be used if the backend is updated to connect to a Qdrant server instead of local storage.

## Project Structure

```text
api/                 FastAPI application, request models, and tests
crawler/             Playwright crawler, cleaning pipeline, and outputs
rag/                 Chunking, indexing, retrieval, context, and generation
llm/                 Provider gateway, routing, caching, retries, and rate limiting
guardrails/          NeMo Guardrails configuration and safety checks
memory/              SQLite models, database manager, and conversation repository
website/             React and Vite frontend
data/                Local runtime database and Docker storage
```

## Data and Privacy

Conversation messages are stored locally in SQLite under `data/chat_memory.db` unless `SQLITE_DB_PATH` or `CHAT_MEMORY_DB_PATH` overrides the location. API keys belong in environment variables and should not be committed to the repository.

## License

No license has been added to this repository.