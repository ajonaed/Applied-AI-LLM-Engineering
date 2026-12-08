# Applied AI / LLM Engineering

A project-first learning repository documenting my transition from software engineering into **Applied AI / LLM Engineering**.

The goal of this repository is not only to learn AI frameworks, but to build the Python, backend, reliability, observability, asynchronous programming, and system-design skills required to build production-oriented AI applications.

Each roadmap week focuses on an engineering concept and applies it through a practical project. Each project builds on the foundations established in previous milestones.

**Current progress:** Weeks 1–4 completed — Python and Backend Engineering Foundations.

---

## Engineering Principles

This repository follows several core principles:

* Learn by building
* Understand the system instead of memorizing code
* Clean architecture over notebook-only development
* Observability from the beginning
* Failure-aware engineering
* Automated testing
* Measure performance instead of guessing
* Reuse engineering concepts across projects
* Increase implementation independence over time

---

# Learning Roadmap

## Phase 1 — Python & Backend Engineering Foundations

**Status: Completed (Weeks 1–4)**

```text
Observability
      ↓
Retry & Reliability
      ↓
Async Programming
      ↓
FastAPI Services
```

Topics covered:

* decorators
* structured logging and latency measurement
* retry, exponential backoff, and jitter
* exception design and failure isolation
* asyncio and asynchronous HTTP
* concurrent provider execution and timeouts
* REST API development
* request and response validation
* dependency injection and application lifespan
* shared application state
* automated service and API testing

## Phase 2 — Applied ML & NLP

**Status: Upcoming**

Planned topics:

* embeddings
* semantic search
* vector databases
* retrieval pipelines

## Phase 3 — Applied AI Systems

**Status: Planned**

Planned topics:

* Retrieval-Augmented Generation (RAG)
* tool calling
* AI agents
* memory systems
* multi-agent workflows

## Phase 4 — Production Engineering

**Status: Planned**

Planned topics:

* deployment
* monitoring
* evaluation
* system design
* performance optimization

---

# Weekly Projects

| Week | Project | Core Topics | Status |
| --- | --- | --- | --- |
| 1 | [Observability Decorators](./01-observability-decorators/) | Decorators, logging, metrics, latency | ✅ Completed |
| 2 | [Retry & Backoff](./02-retry-backoff/) | Retry policy, jitter, structured failures | ✅ Completed |
| 3 | [Async LLM Aggregator](./03-async-llm-aggregator/) | asyncio, concurrency, Ollama, timeout, async retry | ✅ Completed |
| 4 | [AI Multi-Provider Inference API](./04-AI-Multi-Provider/) | FastAPI, Pydantic, dependency injection, lifespan, API testing | ✅ Completed |

---

# Week 1 — Observability Decorators

Directory: [`01-observability-decorators/`](./01-observability-decorators/)

### Main Topics

* Python decorators
* execution-time measurement
* structured JSON logging
* latency tracking
* thread-safe metrics
* p95 latency
* reusable observability utilities

### Project Outcome

Built reusable instrumentation that can measure execution time, record structured logs, and summarize latency metrics.

```text
function execution
        ↓
clock decorator
        ↓
latency measurement
        ↓
structured logging
        ↓
metrics summary
```

---

# Week 2 — Retry & Backoff

Directory: [`02-retry-backoff/`](./02-retry-backoff/)

### Main Topics

* retry patterns
* exponential backoff
* jitter
* transient failures
* structured retry logging
* pytest testing

### Project Outcome

Built a retry mechanism capable of recovering from simulated temporary failures while limiting retry attempts and recording retry behavior.

Conceptual flow:

```text
operation
   ↓
failure
   ↓
retryable?
   ├── no → raise
   │
   └── yes
        ↓
     backoff
        ↓
      retry
```

---

# Week 3 — Async LLM Provider Aggregator

Directory: [`03-async-llm-aggregator/`](./03-async-llm-aggregator/)

### Main Topics

* `async` / `await`
* coroutines
* event loop behavior
* `asyncio.gather()`
* asynchronous concurrency
* `asyncio.wait_for()`
* partial failure handling
* async retry
* exponential backoff
* jitter
* asynchronous HTTP
* local Ollama integration
* custom exception hierarchy
* structured logging
* latency metrics
* pytest async testing

### Architecture

```mermaid
flowchart TD
    Main[main.py] --> Aggregator[AsyncAggregator]
    Aggregator --> Retry[Async Retry]
    Retry --> Mock[Mock Providers]
    Retry --> Ollama[Ollama Client]
    Ollama --> API[Local Ollama]
    Retry --> Logs[Structured Logging]
    Retry --> Metrics[Latency Metrics]
    Aggregator --> Main
```

### Project Outcome

Built an asynchronous provider gateway that can:

* execute multiple providers concurrently
* retain successful results when another provider fails
* enforce provider execution timeouts
* retry only transient failures
* use non-blocking async backoff
* apply exponential backoff and jitter
* integrate with a local Ollama model
* normalize responses into a common model
* record structured operational logs
* test async failure scenarios automatically

---

# Week 4 — AI Multi-Provider Inference API

Directory: [`04-AI-Multi-Provider/`](./04-AI-Multi-Provider/)

[Project documentation and setup instructions](./04-AI-Multi-Provider/README.md)

### Main Topics

* FastAPI and REST API design
* Pydantic request and response models
* modular routing with `APIRouter`
* dependency injection with `Depends()`
* application lifespan management
* shared, process-local application state
* asynchronous service integration
* HTTP status codes and validation
* per-provider timeouts and partial failure handling
* independent retry simulation state across inference requests
* structured logging and latency metrics
* automated API testing with FastAPI `TestClient`

### Architecture

```mermaid
flowchart TD
    Consumer[API Consumer / Swagger UI] --> App[FastAPI Application]
    App --> Health[Health and Providers Router]
    App --> Inference[Inference Router]
    App --> History[Request History Router]

    Lifespan[Application Lifespan] --> State[Shared Clients and In-Memory History]
    State --> DI[Dependency Injection]
    DI --> Health
    DI --> Inference
    DI --> History

    Inference --> Aggregator[AsyncAggregator]
    Aggregator --> Retry[Per-Provider Timeout and Async Retry]
    Retry --> Mock[Mock Providers]
    Retry --> Ollama[Ollama Client]
    Ollama --> Model[Local Ollama API]
    Retry --> Logs[Structured Logs]
    Retry --> Metrics[Latency Metrics]
    Aggregator --> Results[Structured Provider Results]
    Results --> Inference
    Inference --> State
    Inference --> Output[Inference Output Writer]
    Inference --> Response[Validated HTTP Response]
```

### API Endpoints

| Method | Endpoint | Responsibility |
| --- | --- | --- |
| GET | `/health` | Application liveness check |
| GET | `/providers` | Configured provider metadata |
| POST | `/inference` | Execute concurrent multi-provider inference |
| GET | `/requests` | List stored inference records with a validated limit |
| GET | `/requests/{request_id}` | Retrieve an individual inference record |
| GET | `/requests/status/{status}` | Filter provider results by success or failure |

### Project Outcome

Built a modular FastAPI service that exposes the asynchronous provider engine developed in Week 3 through a documented and tested HTTP API.

The application can:

* execute four configured providers concurrently (three mock providers and one Ollama client)
* validate incoming prompts and return structured provider results
* preserve successful responses when individual providers fail
* enforce a timeout budget across each provider's retry sequence
* reuse provider instances initialized during application startup
* isolate simulated retry counters across sequential and concurrent requests
* store inference records in memory and retrieve them by request ID
* generate structured operational logs and per-attempt latency metrics
* expose interactive OpenAPI documentation through Swagger UI

### Testing & Verification

| Verification | Result |
| --- | --- |
| Automated test suite | 30/30 passed |
| API endpoints | 6 implemented |
| Concurrent execution and retry isolation | Verified |
| Partial provider failure handling | Verified |
| HTTP request validation and history retrieval | Verified |
| Startup and shutdown observability | Verified in integration testing |
| Ollama HTTP integration | Verified using a simulated HTTP server |

The automated tests and HTTP integration checks were performed against application commit [`c296f47`](https://github.com/ajonaed/Applied-AI-LLM-Engineering/commit/c296f479073f83aec272cb74c33775de92264dbe). The simulated Ollama server verified the HTTP integration and connection-failure behavior, not actual model inference. A fresh installation using the subsequently committed dependency file was not part of that verification.

Run the test suite from the Week 4 project directory:

```bash
python -m pytest -v
```

### Current Limitations

* Request history and latency metrics are process-local and reset on restart; the application is intended for single-worker use.
* There is no persistent database or distributed application state.
* Authentication, authorization, rate limiting, and public deployment are outside this milestone's scope.
* The inference output writer uses synchronous file I/O.
* Real LLM inference requires a running Ollama service and the configured model.

This capstone establishes the backend and reliability foundation for subsequent Applied AI projects. It is a learning application, not a production-ready deployment.

---

# Current Repository Structure

```text
Applied-AI-LLM-Engineering/
│
├── 01-observability-decorators/
│
├── 02-retry-backoff/
│
├── 03-async-llm-aggregator/
│
├── 04-AI-Multi-Provider/
│
├── .gitignore
├── LICENSE
└── README.md
```

Each project directory contains the implementation and supporting material for that week's engineering topic.

---

# Current Tech Stack

| Category | Technologies |
| --- | --- |
| Language | Python |
| Backend / Networking | asyncio, HTTPX, FastAPI, Uvicorn |
| Validation / API Documentation | Pydantic, OpenAPI, Swagger UI |
| AI / LLM | Ollama, Gemma 3 (`gemma3:4b`) |
| Testing | pytest, pytest-asyncio, FastAPI TestClient |
| Observability | Python logging, structured JSON logs, TimedRotatingFileHandler, custom latency metrics |
| Configuration | python-dotenv, environment variables |
| Version Control | Git, GitHub |

---

# Learning Approach

The projects are intentionally incremental. Concepts introduced in earlier weeks are reused in later projects.

```text
Week 1 — Observability
     │
     ▼
Week 2 — Retry + Observability
     │
     ▼
Week 3 — Async + Retry + Observability + LLM Provider
     │
     ▼
Week 4 — FastAPI + Validation + Dependency Injection
         + Async Provider Engine + API Testing
```

This allows each project to add one new engineering layer instead of starting from zero.

The completed foundation will be reused as the roadmap advances into applied ML, retrieval, LLM systems, and production engineering.

---

# Development Philosophy

The goal is to progress from:

```text
Understand code after explanation
```

toward:

```text
Requirement
    ↓
Design
    ↓
Implementation
    ↓
Testing
    ↓
Debugging
    ↓
Documentation
```

Each project is used not only to learn syntax but to practice how multiple components interact inside a real application.

---

# Upcoming Work

With the Python and backend engineering foundation completed, the next phase will build toward applied ML and NLP capabilities, followed by retrieval-based AI systems and production engineering.

Planned progression:

```text
Python & Backend Foundations (Completed)
   ↓
Embeddings
   ↓
Semantic Search
   ↓
Vector Databases
   ↓
RAG
   ↓
Tool Calling
   ↓
Agents
   ↓
Deployment & Monitoring
```

The roadmap is milestone-based. Future project scopes will be defined as each engineering milestone begins.

---

# Author

**Abdullah Jonaed**

Software Engineer → Applied AI / LLM Engineer
