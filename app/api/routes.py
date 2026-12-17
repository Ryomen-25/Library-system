from fastapi import APIRouter

from app.api.dependencies import Chat, Loans
from app.api.schemas import BookOut, ChatIn, ChatOut, LoanIn, LoanOut

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/books", response_model=list[BookOut])
def books(loans: Loans, q: str = ""):
    return loans.search(q)


@router.post("/loans", response_model=LoanOut, status_code=201)
def request_loan(body: LoanIn, loans: Loans):
    return loans.request(body.member_id, body.book_id)


@router.post("/loans/{loan_id}/confirm", response_model=LoanOut)
def confirm_loan(loan_id: str, loans: Loans):
    return loans.confirm(loan_id)


@router.post("/chat", response_model=ChatOut)
def chat(body: ChatIn, service: Chat):
    return {"answer": service.answer(body.question)}
