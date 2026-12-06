from contextlib import asynccontextmanager

from fastapi import FastAPI
from src.api.routers import health, inference, request
from src.clients.mock_client import MockClient
from src.clients.ollama_client import OllamaClient


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting up...\n Initializing the models...")
    # Add any startup logic here, such as initializing models or resources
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
    try:
        yield
    finally:
        print("Shutting down...")


app = FastAPI(lifespan=lifespan)

app.include_router(health.router)
app.include_router(inference.router)
app.include_router(request.router)
