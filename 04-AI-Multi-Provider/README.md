# AI Multi-Provider Inference API

**Week 4 — Applied AI / LLM Engineering**

A modular FastAPI service that exposes an asynchronous multi-provider inference engine through REST endpoints. It builds on the observability, retry, timeout, and concurrency components developed in Weeks 1–3 of this learning roadmap.

The objective is to demonstrate how an existing asynchronous AI service can be turned into a tested, maintainable HTTP API without rewriting its core execution logic.

## Features

- Concurrent inference across mock providers and a local Ollama model.
- Per-provider timeouts, retryable error classification, exponential backoff, and configurable jitter.
- Partial failure isolation: successful results are preserved when another provider fails.
- Pydantic request validation and structured inference responses.
- Shared provider instances initialized through FastAPI lifespan and accessed through dependency injection.
- Independent retry simulation state for each inference operation, including concurrent requests.
- In-memory request history, lookup by ID, validated result limits, and provider-result status filtering.
- Structured JSON logging, daily log rotation, inference output reporting, and latency metrics.
- Automated service and API tests using pytest, pytest-asyncio, and FastAPI TestClient.

## Architecture

```mermaid
flowchart TD
    Consumer[API consumer / Swagger UI] --> API[FastAPI application]
    API --> Health[Health and providers router]
    API --> Inference[Inference router]
    API --> HistoryRouter[Request history router]
    Lifespan[Application lifespan] --> State[Shared clients and request history]
    State --> Dependencies[Dependency injection]
    Dependencies --> Health
    Dependencies --> Inference
    Dependencies --> HistoryRouter
    Inference --> Aggregator[AsyncAggregator]
    Aggregator --> Retry[Per-provider timeout and retry]
    Retry --> Mock[MockClient]
    Retry --> Ollama[OllamaClient]
    Ollama --> Model[Local Ollama API]
    Retry --> Metrics[Shared LatencyTracker]
    Retry --> Logs[Structured JSON logs]
    Aggregator --> Results[Structured provider results]
    Results --> Inference
    Inference --> State
    Inference --> Output[Inference output writer]
    Inference --> Response[HTTP response]
    Lifespan --> Logs
    Metrics --> Logs
```

### Inference request flow

1. FastAPI validates the incoming JSON body using `AIInferenceRequest`.
2. A dependency retrieves the provider clients initialized during application startup.
3. `AsyncAggregator` creates a new operation for each provider and runs them concurrently using `asyncio.gather()`.
4. Each provider operation is executed through `retry_async()` and bounded by `asyncio.wait_for()`.
5. Successful and failed provider results are normalized into `ProviderResponse` objects.
6. The endpoint assigns a request ID, saves the inference record in memory, writes the inference output, and returns an `AIInferenceResponse`.

The timeout covers a provider's complete retry sequence, including backoff. A provider failure does not automatically turn the entire inference request into an HTTP error.

## Project structure

```text
04-AI-Multi-Provider/
├── main.py
├── README.md
├── requirements.txt
├── src/
│   ├── aggregator.py
│   ├── config.py
│   ├── api/
│   │   ├── dependencies.py
│   │   ├── schemas.py
│   │   └── routers/
│   │       ├── health.py
│   │       ├── inference.py
│   │       └── request.py
│   ├── clients/
│   │   ├── mock_client.py
│   │   └── ollama_client.py
│   ├── observability/
│   │   ├── logHelper.py
│   │   ├── metrics.py
│   │   └── writer.py
│   └── utils/
│       ├── exceptions.py
│       └── retry.py
└── tests/
    ├── conftest.py
    ├── test_api_health.py
    ├── test_api_inference.py
    ├── test_api_request.py
    ├── test_aggregator.py
    └── test_retry.py
```

Package initialization files and empty placeholders are omitted for clarity. The `logs/` and `output/` directories are created locally and excluded from version control.

| Component | Responsibility |
| --- | --- |
| `main.py` | Application assembly, lifespan, shared resources, startup/shutdown logging |
| `src/api/routers/` | HTTP routing, inference execution coordination, history retrieval |
| `src/api/dependencies.py` | Shared client access and validated request lookup |
| `src/api/schemas.py` | Pydantic request and response models |
| `src/aggregator.py` | Concurrent provider orchestration, timeouts, failure normalization |
| `src/clients/` | Mock and Ollama provider implementations |
| `src/utils/` | Retry policy and custom exception hierarchy |
| `src/observability/` | Logging, latency tracking, and output reporting |
| `tests/` | Service-level regression tests and API behavior tests |

## Installation

### Prerequisites

- Python 3.13
- Git
- Ollama and a locally available model for real inference (not required for the mock-based test suite)

Clone the repository and enter the Week 4 project directory:

```powershell
git clone https://github.com/ajonaed/Applied-AI-LLM-Engineering.git
cd Applied-AI-LLM-Engineering/04-AI-Multi-Provider
```

Create and activate a virtual environment (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux, activate the environment with `source .venv/bin/activate` instead.

The project uses FastAPI, Uvicorn, Pydantic, HTTPX, python-dotenv, pytest, and pytest-asyncio. Refer to `requirements.txt` for the project's dependency list.

### Ollama configuration

Install [Ollama](https://ollama.com/) and pull the default model:

```bash
ollama pull gemma3:4b
```

Ensure the Ollama service is running. If needed, start it using `ollama serve` in a separate terminal.

The project loads configuration from environment variables. A local `.env` file in the project directory can override the defaults:

```dotenv
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gemma3:4b
REQUEST_TIMEOUT_SECONDS=60
SERVICE_NAME=ai-llm-service
APP_ENV=dev
```

| Variable | Purpose |
| --- | --- |
| `OLLAMA_BASE_URL` | Address of the Ollama server |
| `OLLAMA_MODEL` | Model used for local inference |
| `REQUEST_TIMEOUT_SECONDS` | HTTP timeout for the Ollama client |
| `SERVICE_NAME` | Service identifier in structured logs |
| `APP_ENV` | Environment identifier in structured logs |

The aggregator separately defaults to a 60-second per-provider operation timeout. Changing the Ollama HTTP timeout does not automatically change the aggregator's timeout.

## Running the API

From the project directory:

```powershell
python -m uvicorn main:app --reload
```

| Resource | URL |
| --- | --- |
| Swagger UI | <http://127.0.0.1:8000/docs> |
| ReDoc | <http://127.0.0.1:8000/redoc> |
| OpenAPI schema | <http://127.0.0.1:8000/openapi.json> |
| Health check | <http://127.0.0.1:8000/health> |

Use Swagger UI to execute requests and inspect validation and response schemas. Press `Ctrl+C` to stop the application and trigger lifespan shutdown logging.

## API reference

| Method | Endpoint | Description | Expected status codes |
| --- | --- | --- | --- |
| GET | `/health` | Check whether the API is running | 200 |
| GET | `/providers` | List configured providers | 200 |
| POST | `/inference` | Submit a prompt and return aggregated results | 200, 422 |
| GET | `/requests` | Retrieve saved inference records | 200, 422 |
| GET | `/requests/{request_id}` | Retrieve a specific inference record | 200, 404, 422 |
| GET | `/requests/status/{status}` | Filter provider results by success or failure | 200, 422 |

### `GET /health`

Returns a liveness response:

```json
{"status": "ok"}
```

This endpoint does not check external provider connectivity.

### `GET /providers`

The default configuration contains four provider clients:

| Provider | Behavior |
| --- | --- |
| Retry Client | Simulates two transient failures before succeeding on the third attempt |
| Permanent Failure Client | Simulates a non-retryable failure |
| Normal Client | Returns a simulated successful response |
| Ollama client | Calls a local LLM through Ollama's `/api/generate` endpoint |

The mock clients generate synthetic strings, not actual LLM answers. Provider status labels, if returned, are configuration metadata rather than live connectivity checks.

### `POST /inference`

Request body:

```json
{
  "prompt": "Explain asynchronous programming in Python."
}
```

The prompt must be a string between 3 and 500 characters long. Invalid input is rejected with HTTP 422 before provider execution.

Illustrative response showing both successful and failed provider results (the default configuration returns four provider entries):

```json
{
  "request_id": 1,
  "prompt": "Explain asynchronous programming in Python.",
  "responses": [
    {
      "provider": "Normal Client",
      "response": "a7Bc9De2Fg4Hi6Jk8Lm0Np3Qr",
      "latency_seconds": 1.501,
      "success": true,
      "error": null
    },
    {
      "provider": "Permanent Failure Client",
      "response": null,
      "latency_seconds": null,
      "success": false,
      "error": "Permanent Failure Client simulated permanent failure"
    }
  ]
}
```

HTTP 200 indicates that the inference request was processed and a structured result was produced. It does not guarantee that every provider succeeded. Inspect each provider's `success` and `error` fields.

### Request history

- `GET /requests` returns a list of saved inference records. An empty history returns `[]`.
- `GET /requests?limit=2` returns up to two records. The limit defaults to 10 and must be between 1 and 50.
- `GET /requests/1` returns the full record for request ID 1, if present.
- `GET /requests/999999` returns HTTP 404 if that positive ID does not exist.
- `GET /requests/0` returns HTTP 422 because request IDs must be positive integers.

The additional endpoint `GET /requests/status/false` returns failed provider results associated with their original request IDs. Use `true` to retrieve successful results. This is a provider-result filter, not an overall inference-request status filter.

## Concurrency, retries, and failure isolation

Each provider operation follows this execution path:

```text
AsyncAggregator.aggregate(prompt)
    └── concurrent provider tasks (asyncio.gather)
        └── asyncio.wait_for
            └── retry_async
                └── provider operation
                    └── client.generate(prompt)
```

Only exceptions derived from `TransientProviderError` are retried. Permanent errors are returned as failed provider results without additional retry attempts.

The default aggregator allows three total attempts, with a one-second initial backoff and no jitter. Jitter can be enabled through the aggregator configuration. The exponential delay grows between retry attempts:

```python
delay = base_delay * (2 ** (attempt - 1))
```

`MockClient.new_operation()` creates a closure with its own attempt counter for each inference operation. The same closure is reused by the retry loop, while a subsequent inference creates a new closure. This keeps simulated retry behavior independent across requests without recreating shared provider clients or resetting a shared counter during concurrent operations.

## Application lifecycle and observability

The FastAPI lifespan context manager initializes provider clients and request history once per application lifecycle. It resets the shared latency tracker and records startup timing. On shutdown, it writes the cumulative latency summary and application lifetime.

| File | Contents |
| --- | --- |
| `logs/app.log` | JSON startup/shutdown events, retry events, successful provider attempts, and latency summary |
| `output/output.txt` | Appended inference results, provider errors, and total aggregation timing |

The logger uses a `TimedRotatingFileHandler` configured for daily rotation with up to 30 backups.

The latency tracker records individual provider attempts in `retry_async()`, including failed attempts. The shutdown summary reports the number of samples, mean, p95, minimum, and maximum latency. These measurements are process-local and are not the same as HTTP request counts or full request latency.

The inference endpoint separately measures elapsed aggregation and history-record creation time, before writing its output file. Backoff delays contribute to total aggregation duration but are outside the individual attempt timers.

## Testing

Run the complete test suite from the Week 4 project directory:

```powershell
python -m pytest -v
```

To run a specific group or rerun failures:

```powershell
python -m pytest tests/test_aggregator.py -v
python -m pytest tests/test_api_inference.py -v
python -m pytest --lf -v
```

The final test suite includes the following coverage:

| Test file | Coverage |
| --- | --- |
| `test_api_health.py` | Health check, configured providers, empty provider list |
| `test_api_inference.py` | Successful inference, invalid prompt, partial failure, unique request IDs |
| `test_api_request.py` | Empty/populated history, limit behavior, record retrieval, 404 and 422 responses |
| `test_aggregator.py` | Concurrent execution, timeouts, result isolation, failure details, sequential and concurrent retry-state isolation |
| `test_retry.py` | Transient recovery, retry exhaustion, non-retryable failures |

The `TestClient` fixture uses a context manager to execute the FastAPI lifespan for each API test. Core inference tests substitute mock providers, so they do not require a running Ollama server. Temporary output files isolate API test output from normal inference output; the shared application logger can still write to `logs/app.log`.

## Current limitations

This is a learning capstone, not a production deployment.

- Request history and latency metrics are in memory and are reset on restart. IDs are unique within the current application history, not across restarts or processes.
- Use a single application worker for consistent in-memory history. There is no database or distributed state.
- Authentication, authorization, rate limiting, and public deployment security are outside the current project scope.
- The local output writer uses synchronous file I/O. Output files, history, and stored latency samples can grow during long-running usage.
- Provider metadata does not establish live provider availability. Ollama must be running with the configured model for real inference.
- Inference output and request history can contain generated or sensitive content. Use non-sensitive test prompts and keep generated files out of version control.

## Learning outcomes

This capstone integrates the first four milestones of the Applied AI / LLM Engineering roadmap:

| Milestone | Skills applied |
| --- | --- |
| Week 1 | Python decorators, execution timing, structured logging, observability |
| Week 2 | Exception classification, exponential backoff, retry utilities |
| Week 3 | Asyncio, concurrent provider execution, HTTPX, timeouts, partial failures, Ollama |
| Week 4 | FastAPI, APIRouter, Pydantic, dependency injection, lifespan, HTTP validation, API testing |

The central engineering lesson is that reliable AI applications require more than model calls. They require clear service boundaries, controlled resource lifetimes, predictable error handling, observability, and automated verification.

This project establishes the API and reliability foundation for subsequent Applied AI engineering milestones.
