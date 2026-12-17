from pathlib import Path

import typer

from ..core.config import Settings
from ..core.container import Container
from ..core.errors import LibraryError
from ..core.logging import setup_logging

app = typer.Typer(help="Library management system", no_args_is_help=True)


def box() -> Container:
    settings = Settings()
    setup_logging(settings.log_level)
    return Container(settings)


@app.command()
def add(path: Path, title: str = "", author: str = "", copies: int = typer.Option(1, min=1)):
    print("Book id:", box().ingestion.ingest(path.name, path.read_bytes(), title, author, copies))


@app.command("list")
def list_books():
    for b in box().registry.books():
        print(f"{b['id']}. {b['title']} ({b['available']}/{b['copies']})")


@app.command()
def borrow(book_id: int, member: str):
    c = box()
    print(c.registry.borrow(book_id, member, c.settings.loan_days))


@app.command("return")
def give_back(loan_id: int):
    box().registry.give_back(loan_id)
    print("Returned")


@app.command()
def ask(question: str):
    try:
        r = box().ask.ask(question)
    except LibraryError as e:
        raise SystemExit(str(e))
    print(r["answer"], "\nSources:", ", ".join(r["sources"]))


@app.command()
def serve(port: int = 8000):
    import uvicorn
    uvicorn.run("library.interfaces.factory:create_app", factory=True, port=port)
