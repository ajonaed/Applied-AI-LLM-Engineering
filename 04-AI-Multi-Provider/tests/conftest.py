import pytest
from fastapi.testclient import TestClient

from main import app
from src.observability import writer


@pytest.fixture
def client(monkeypatch, tmp_path):
    # Keep test inference output separate from the real output.txt.
    monkeypatch.setattr(writer, "output_file_path", tmp_path / "output.txt")

    # Entering and exiting TestClient runs startup and shutdown.
    with TestClient(app) as test_client:
        yield test_client
