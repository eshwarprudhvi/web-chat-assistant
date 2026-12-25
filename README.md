# RAG Web Chat Assistant

A full-stack RAG assistant that answers questions about a website, returns the source of each answer, and points the user to the right page.

**98% Recall@1 and 100% Recall@5** on a 50-question retrieval test set.

`Python` `FastAPI` `LangChain` `Qdrant` `Gemini` `Groq` `React` `TypeScript`

<!-- Add a screenshot or GIF of the chat here:
![Chat assistant demo](docs/demo.gif)
-->

[Features](#features) • [How it works](#how-it-works) • [Evaluation](#evaluation) • [Getting started](#getting-started) • [API](#api) • [Limitations](#limitations-and-next-steps)

## Overview

Visitors often can't find what they need on a website, and a plain LLM will guess when it doesn't know. This project crawls a site, indexes its content, and answers only from what it retrieves. Each API response includes the IDs of the source chunks it used and, where relevant, a link to the exact page section.

The demo site is **WorkFlowHub**, a fictional project management product included in this repository. Its 11 pages are indexed as 129 chunks.

## Features

**Retrieval**
- Dense semantic search using Gemini embeddings and Qdrant (default)
- BM25 keyword search and hybrid search (Reciprocal Rank Fusion), included for comparison
- Structure-aware chunking that keeps page sections together

**Answers**
- Grounded responses with source chunk IDs and a navigation target
- Token-by-token streaming over Server-Sent Events
- Conversation memory in SQLite, limited to 20 turns per conversation
- A rule-based gate that sends only follow-up questions to the LLM for rewriting

**Reliability**
- LLM gateway with retries, exponential backoff and optional Gemini-to-Groq fallback
- In-memory response cache and per-client rate limiting
- Strict request validation and request IDs in the logs

## How it works

```mermaid
flowchart TD
    UI["React chat widget"] -->|"POST /chat or /chat/stream"| API["FastAPI"]
    API --> MEM[("SQLite memory")]
    API --> GATE{"Follow-up question?"}
    GATE -->|Yes| RW["Rewrite with LLM"]
    GATE -->|No| RET["Dense retriever"]
    RW --> RET
    RET --> QD[("Qdrant")]
    RET --> CTX["Context builder: top 5 chunks"]
    CTX --> GW["LLM gateway"]
    GW --> GEM["Gemini"]
    GW -.->|"if Gemini fails"| GROQ["Groq"]
    GW --> OUT["Answer, sources and page link"]
```

The knowledge index is built separately:

```text
Crawl (Playwright) -> Clean -> Chunk -> Index (Qdrant + BM25)
```

### Design decisions

| Decision | Reason |
|---|---|
| Dense search by default, not hybrid | It reached 100% Recall@5 on the test set, so hybrid search had no room to improve that score |
| Rules decide when to rewrite a question | Standalone questions skip an extra LLM call |
| Fallback only for temporary errors | Problems such as a bad request should fail clearly, not be retried elsewhere |

## Evaluation

The test set has 50 labelled questions in 12 categories, including how-to, pricing, navigation, paraphrased and very short questions.

| Method | Recall@1 | Recall@5 |
|---|---:|---:|
| Dense (default) | 98% | 100% |

Reproduce the result, and compare it with BM25 and hybrid search:

```bash
uv run python rag/evaluate_retrieval.py
```

The script also reports Recall@3, MRR and a breakdown by category. It needs a Gemini API key. Stop the API first, because local Qdrant storage can be opened by only one process at a time.

These scores measure retrieval, not the quality of the generated answers, and the dataset is small.

## Getting started

### Requirements

- Python 3.14 and [uv](https://docs.astral.sh/uv/)
- Node.js 18 or later
- A Google Gemini API key
- A Groq API key (only for fallback)

### 1. Clone and install

```bash
git clone https://github.com/eshwarprudhvi/web-chat-assistant.git
cd web-chat-assistant
uv sync
```

### 2. Add your settings

Create a `.env` file in the project root:

```dotenv
GEMINI_API_KEY=your_gemini_api_key

# Optional: use Groq when Gemini is unavailable
LLM_FALLBACK_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key
```

If you don't have a Groq key, leave out both Groq lines.

<details>
<summary>All optional settings</summary>

| Variable | Example value | Purpose |
|---|---|---|
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Answer model |
| `EMBEDDING_MODEL` | `models/gemini-embedding-001` | Embedding model; must match the index |
| `QDRANT_COLLECTION` | `chat_assitant` | Collection name; spelled this way in the included index |
| `LLM_PROVIDER` | `gemini` | Main provider: `gemini` or `groq` |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Groq model |
| `CORS_ORIGINS` | `http://localhost:3000` | Allowed frontend origins |
| `SQLITE_DB_PATH` | `./data/chat_memory.db` | Conversation database |
| `MAX_CONVERSATION_TURNS` | `20` | Turns allowed per conversation |
| `MAX_RECENT_MESSAGES` | `20` | Recent messages kept as context |
| `LLM_RATE_LIMIT_ENABLED` | `true` | Turn rate limiting on or off |
| `LLM_RATE_LIMIT_REQUESTS` | `20` | Requests allowed per window |
| `LLM_RATE_LIMIT_WINDOW_SECONDS` | `60` | Rate limit window |
| `LLM_CACHE_ENABLED` | `true` | Turn response caching on or off |
| `LLM_CACHE_TTL_SECONDS` | `300` | How long responses stay cached |
| `LLM_CACHE_MAX_SIZE` | `1000` | Maximum cached responses |
| `LLM_MAX_RETRIES` | `2` | Retries per provider |
| `LLM_RETRY_BASE_DELAY` | `0.5` | First retry delay, in seconds |
| `LLM_RETRY_MAX_DELAY` | `8.0` | Longest retry delay, in seconds |

</details>

### 3. Start the backend

```bash
uv run python api/app.py
```

The API runs at `http://localhost:8000`, with interactive docs at `http://localhost:8000/docs`.

### 4. Start the frontend

In a second terminal:

```bash
cd website
cp .env.example .env
npm install
npm run dev
```

Open `http://localhost:3000` and ask something like "How do I create a project?"

The repository includes a prebuilt index, so you don't need to crawl anything first.

## API

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/chat` | Return a complete answer |
| `POST` | `/chat/stream` | Stream the answer as `start`, `token`, `complete` and `error` events |

**Request**

```json
{
  "message": "How do I create a project?",
  "conversation_id": "conv_1234567890ab"
}
```

Leave out `conversation_id` to start a new conversation. Messages can be up to 1,000 characters.

**Example response**

```json
{
  "answer": "Create projects under /app/projects. Assign a Project Manager, then set the target budget and due dates.",
  "grounded": true,
  "navigation": {
    "route": "/resources/guides",
    "url": "http://localhost:3000/resources/guides",
    "section_title": "2. Creating Projects and Sprints",
    "selector": null
  },
  "source_chunk_ids": ["resources_guides__2_creating_projects_and_sprints__04"],
  "conversation_id": "conv_1234567890ab",
  "turn_count": 1,
  "remaining_turns": 19
}
```

| Status | Meaning |
|---|---|
| `404` | The conversation doesn't exist |
| `422` | The request is invalid |
| `429` | The rate limit or conversation limit was reached |

## Rebuilding the index

Do this after changing the website content. Install the extra tools once:

```bash
uv pip install -r requirements.txt
uv run playwright install chromium
```

With the frontend running and the API stopped, run:

```bash
uv run python crawler/crawler.py
uv run python crawler/cleaner.py
uv run python rag/chunker.py
uv run python rag/indexer.py
```

The crawler uses `http://localhost:3000` unless you set `CRAWLER_BASE_URL`.

## Tests

```bash
uv run --with pytest pytest api guardrails llm memory rag
```

Some tests call live services and need API keys.

## Project structure

```text
api/          FastAPI app, request models and API tests
rag/          Chunking, indexing, retrieval, generation and evaluation
llm/          Provider gateway: routing, retries, fallback, cache, rate limits
memory/       SQLite conversation storage
guardrails/   NeMo Guardrails module (not connected to the API yet)
crawler/      Playwright crawler and content cleaning
website/      React demo site and chat widget
```

## Limitations and next steps

- **Guardrails:** checks for prompt injection, off-topic questions and unsafe output exist as a separate module, but the API doesn't call them yet.
- **Answer quality:** only retrieval is measured. Next step: evaluate whether answers are correct and faithful to their sources.
- **Scale:** the index is stored in a local folder, which suits a demo. `docker-compose.yml` includes a Qdrant server for a future move.
- **Cache and rate limits:** these are held in memory, so they reset on restart and aren't shared between servers.

## Privacy

Conversations are stored locally in SQLite. Questions and retrieved content are sent to Gemini, or to Groq when fallback is used. Keep API keys in `.env`, and never commit that file.

## Author

**Kavali Prudhvishwar** · [GitHub](https://github.com/eshwarprudhvi) · [LinkedIn](https://www.linkedin.com/in/prudhvishwar/)
