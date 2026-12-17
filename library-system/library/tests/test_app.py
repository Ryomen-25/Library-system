from fastapi.testclient import TestClient

from library.core.config import Settings
from library.interfaces.factory import create_app


def test_flow(tmp_path):
    app = create_app(Settings(data_dir=tmp_path))
    app.state.c.ask.llm.complete = lambda messages: "ok"
    api = TestClient(app)
    book = api.post("/books", files={"file": ("py.txt", b"Python generators yield values")}).json()["book_id"]
    loan = api.post(f"/books/{book}/borrow", json={"member": "Ali"}).json()
    assert api.post(f"/books/{book}/borrow", json={"member": "Sara"}).status_code == 409
    assert api.post(f"/loans/{loan['loan_id']}/return").status_code == 200
    assert api.post("/ask", json={"question": "python generators"}).json()["sources"] == ["py"]
    assert api.post("/books", files={"file": ("x.exe", b"a")}).status_code == 400
