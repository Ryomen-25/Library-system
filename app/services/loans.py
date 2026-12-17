import json
from pathlib import Path
from threading import Lock
from uuid import uuid4

from app.core.errors import AlreadyConfirmed, BookNotFound, LoanLimit, LoanNotFound, NoCopies

MAX_LOANS = 3


class LoanService:
    def __init__(self, books_path: Path):
        self.books = {b["id"]: b for b in json.loads(books_path.read_text(encoding="utf-8"))}
        self.loans: dict[str, dict] = {}
        self.lock = Lock()

    def _available(self, book_id: str) -> int:
        taken = sum(l["book_id"] == book_id for l in self.loans.values())
        return self.books[book_id]["copies"] - taken

    def search(self, q: str = "") -> list[dict]:
        q = q.casefold()
        return [
            {**b, "available": self._available(b["id"])}
            for b in self.books.values()
            if q in f"{b['title']} {b['author']}".casefold()
        ]

    def request(self, member_id: str, book_id: str) -> dict:
        with self.lock:  # two requests must not take the last copy
            if book_id not in self.books:
                raise BookNotFound("No book with this id.")
            if sum(l["member_id"] == member_id for l in self.loans.values()) >= MAX_LOANS:
                raise LoanLimit(f"A member can hold at most {MAX_LOANS} loans.")
            if self._available(book_id) < 1:
                raise NoCopies("No copies are available.")
            loan = {"id": uuid4().hex, "member_id": member_id, "book_id": book_id, "status": "pending"}
            self.loans[loan["id"]] = loan
            return dict(loan)

    def confirm(self, loan_id: str) -> dict:
        with self.lock:
            loan = self.loans.get(loan_id)
            if loan is None:
                raise LoanNotFound("No loan request with this id.")
            if loan["status"] == "confirmed":
                raise AlreadyConfirmed("This loan is already confirmed.")
            loan["status"] = "confirmed"
            return dict(loan)
