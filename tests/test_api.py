import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings


@pytest.fixture
def client(monkeypatch, tmp_path):
    import shutil
    shutil.copy("data/books.json", tmp_path)
    for key, value in {"LLM_BASE_URL": "http://127.0.0.1:1/v1", "LLM_API_KEY": "x",
                       "LLM_MODEL": "x", "DATA_DIR": str(tmp_path)}.items():
        monkeypatch.setenv(key, value)
    get_settings.cache_clear()
    from app.main import app
    with TestClient(app) as c:
        yield c


def test_loan_needs_confirmation(client):
    r = client.post("/loans", json={"member_id": "M-1", "book_id": "B2"})
    assert r.status_code == 201 and r.json()["status"] == "pending"
    assert client.post("/loans", json={"member_id": "M-2", "book_id": "B2"}).status_code == 409
    assert client.post(f"/loans/{r.json()['id']}/confirm").json()["status"] == "confirmed"


def test_upload(client):
    ok = client.post("/documents", files={"file": ("a.md", b"# Rules\nBe quiet.")})
    assert ok.status_code == 201 and ok.json()["chunks"] == 1
    bad = client.post("/documents", files={"file": ("fake.pdf", b"hello")})
    assert bad.status_code == 415 and "fake.pdf" in bad.json()["error"]["message"]


def test_errors_have_one_shape(client):
    for r in (client.get("/nope"), client.post("/loans", json={}), client.post("/chat", json={"question": "hours?"})):
        assert "error" in r.json()
