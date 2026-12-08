from contextlib import asynccontextmanager
import time
from fastapi import FastAPI
from src.api.routers import health, inference, request
from src.clients.mock_client import MockClient
from src.clients.ollama_client import OllamaClient
from src.observability.logHelper import AppLogger
from src.observability.metrics import shared_tracker
from src.observability.writer import (
    mark_start_of_execution,
    write_latency_summary,
    log_file_path,
)

logger = AppLogger.get_logger(str(log_file_path))

@asynccontextmanager
async def lifespan(app: FastAPI):
    start = time.perf_counter()
    logger.info("Application starting")
    # Add any startup logic here, such as initializing models or resources
    shared_tracker.reset()
    mark_start_of_execution()
    retry_client = MockClient(
        name="Retry Client",
        delay=1.2,
        failures_before_success=2,
    )

    permanent_failure_client = MockClient(
        name="Permanent Failure Client",
        delay=2.2,
        should_fail=True,
    )

    normal_client = MockClient(
        name="Normal Client",
        delay=1.5,
    )
    ollama_client = OllamaClient()
    app.state.clients = [
        retry_client,
        permanent_failure_client,
        normal_client,
        ollama_client,
    ]
    app.state.request_history = {}
    startup_elapsed = time.perf_counter() - start
    logger.info(
    "Application startup completed",
    extra={
        "event": "application_startup",
        "provider_count": len(app.state.clients),
        "startup_seconds": round(startup_elapsed, 3),
    },
)
    try:
        yield
    finally:
        
        latency_summary = shared_tracker.summary()

        write_latency_summary(latency_summary)

        uptime = time.perf_counter() - start

        logger.info(
            "Application shutting down",
            extra={
                "event": "application_shutdown",
                "uptime_seconds": round(uptime, 3),
            },
        )


app = FastAPI(lifespan=lifespan)

app.include_router(health.router)
app.include_router(inference.router)
app.include_router(request.router)
