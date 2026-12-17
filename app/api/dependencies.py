from typing import Annotated

from fastapi import Depends, Request

from app.services.chat import ChatService
from app.services.documents import DocumentService
from app.services.loans import LoanService


def loan_service(request: Request) -> LoanService:
    return request.app.state.loans


def chat_service(request: Request) -> ChatService:
    return request.app.state.chat


def document_service(request: Request) -> DocumentService:
    return request.app.state.documents


Documents = Annotated[DocumentService, Depends(document_service)]
Loans = Annotated[LoanService, Depends(loan_service)]
Chat = Annotated[ChatService, Depends(chat_service)]
