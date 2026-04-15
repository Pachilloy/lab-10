import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))
TEST_DB_PATH = ROOT_DIR / "test_lab10.db"
if TEST_DB_PATH.exists():
    TEST_DB_PATH.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH.resolve()}"
os.environ["CLEANUP_INTERVAL_SECONDS"] = "60"
os.environ["BOOK_RETENTION_SECONDS"] = "1"

from fastapi.testclient import TestClient
from main import app


def test_get_books():
    with TestClient(app) as client:
        response = client.get("/books")
        assert response.status_code == 200
        assert len(response.json()) >= 3


def test_create_book_and_manual_cleanup():
    payload = {
        "title": "Temporary Book",
        "author": "Scheduler Demo",
        "genre": "Demo",
        "price": 15.0,
        "year": 2025,
        "auto_cleanup": True,
    }
    with TestClient(app) as client:
        response = client.post("/books", json=payload)
        assert response.status_code == 201
        cleanup_response = client.post("/scheduler/run-cleanup")
        assert cleanup_response.status_code == 200
        assert cleanup_response.json()["deleted_count"] >= 0
        status_response = client.get("/scheduler/status")
        assert status_response.status_code == 200
        assert status_response.json()["running"] is True
