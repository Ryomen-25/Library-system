from fastapi import APIRouter, Form, Request, UploadFile

from ..schemas import BorrowRequest, Loan

router = APIRouter()


@router.post("/books", status_code=201)
def upload(request: Request, file: UploadFile, title: str = Form(""),
           author: str = Form(""), copies: int = Form(1, ge=1)):
    c = request.app.state.c
    data = file.file.read(c.settings.max_upload_mb * 1024 * 1024 + 1)
    return {"book_id": c.ingestion.ingest(file.filename, data, title, author, copies)}


@router.get("/books")
def books(request: Request):
    return request.app.state.c.registry.books()


@router.post("/books/{book_id}/borrow")
def borrow(book_id: int, body: BorrowRequest, request: Request) -> Loan:
    c = request.app.state.c
    return c.registry.borrow(book_id, body.member, c.settings.loan_days)


@router.post("/loans/{loan_id}/return")
def give_back(loan_id: int, request: Request):
    request.app.state.c.registry.give_back(loan_id)
    return {"returned": True}
