import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path

from ..core.errors import NotFound, Unavailable

SCHEMA = """
CREATE TABLE IF NOT EXISTS books(id INTEGER PRIMARY KEY, title TEXT, author TEXT, file TEXT, copies INTEGER);
CREATE TABLE IF NOT EXISTS chunks(book_id INTEGER, text TEXT);
CREATE TABLE IF NOT EXISTS loans(id INTEGER PRIMARY KEY, book_id INTEGER, member TEXT,
  borrowed TEXT, due TEXT, returned TEXT);
"""
BOOKS = """SELECT b.*, b.copies - (SELECT COUNT(*) FROM loans l
  WHERE l.book_id = b.id AND l.returned IS NULL) AS available FROM books b"""


class Registry:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self._db() as db:
            db.executescript(SCHEMA)

    @contextmanager
    def _db(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def add(self, title, author, file, copies, chunks) -> int:
        with self._db() as db:
            book_id = db.execute("INSERT INTO books(title,author,file,copies) VALUES(?,?,?,?)",
                                 (title, author, file, copies)).lastrowid
            db.executemany("INSERT INTO chunks VALUES(?,?)", [(book_id, c) for c in chunks])
        return book_id

    def books(self) -> list[dict]:
        with self._db() as db:
            return [dict(r) for r in db.execute(BOOKS)]

    def chunks(self) -> list[dict]:
        with self._db() as db:
            return [dict(r) for r in db.execute(
                "SELECT c.text, b.title FROM chunks c JOIN books b ON b.id = c.book_id")]

    def borrow(self, book_id: int, member: str, days: int) -> dict:
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")  # no double-lending of the last copy
            book = db.execute(BOOKS + " WHERE b.id = ?", (book_id,)).fetchone()
            if not book:
                raise NotFound("Book not found")
            if book["available"] < 1:
                raise Unavailable("No copies available")
            due = date.today() + timedelta(days=days)
            loan = db.execute("INSERT INTO loans(book_id,member,borrowed,due) VALUES(?,?,?,?)",
                              (book_id, member, str(date.today()), str(due))).lastrowid
        return {"loan_id": loan, "due": str(due)}

    def give_back(self, loan_id: int) -> None:
        with self._db() as db:
            done = db.execute("UPDATE loans SET returned = ? WHERE id = ? AND returned IS NULL",
                              (str(date.today()), loan_id)).rowcount
        if not done:
            raise NotFound("Open loan not found")
