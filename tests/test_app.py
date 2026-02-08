from __future__ import annotations

import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture()
def client(tmp_path):
    db_path = tmp_path / "test.db"
    # ensure file exists
    sqlite3.connect(db_path).close()

    app = create_app(db_url=f"sqlite:///{db_path}", base_url="http://testserver")
    with TestClient(app) as c:
        yield c


def test_shorten_happy_path(client: TestClient):
    r = client.post("/api/shorten", json={"url": "https://example.com"})
    assert r.status_code == 200
    data = r.json()
    assert "short_code" in data
    assert data["short_url"] == f"http://testserver/{data['short_code']}"

    # duplicate returns same short_code
    r2 = client.post("/api/shorten", json={"url": "https://example.com"})
    assert r2.status_code == 200
    assert r2.json()["short_code"] == data["short_code"]


def test_redirect_works_and_counts_click(client: TestClient):
    r = client.post("/api/shorten", json={"url": "https://example.com/path"})
    code = r.json()["short_code"]

    r2 = client.get(f"/{code}", follow_redirects=False)
    assert r2.status_code == 307
    assert r2.headers["location"] == "https://example.com/path"

    stats = client.get(f"/api/stats/{code}")
    assert stats.status_code == 200
    assert stats.json()["clicks"] == 1


def test_invalid_url_rejected(client: TestClient):
    r = client.post("/api/shorten", json={"url": "not-a-url"})
    assert r.status_code == 422


def test_stats_endpoint(client: TestClient):
    r = client.post("/api/shorten", json={"url": "https://example.com/a"})
    code = r.json()["short_code"]

    st = client.get(f"/api/stats/{code}")
    assert st.status_code == 200
    data = st.json()
    assert data["short_code"] == code
    assert data["original_url"] == "https://example.com/a"
    assert isinstance(data["clicks"], int)
    assert "created_at" in data
