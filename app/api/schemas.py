from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class LoanIn(Request):
    member_id: str = Field(pattern=r"^M-\d{1,6}$")
    book_id: str = Field(min_length=1, max_length=20)


class LoanOut(BaseModel):
    id: str
    member_id: str
    book_id: str
    status: Literal["pending", "confirmed"]


class BookOut(BaseModel):
    id: str
    title: str
    author: str
    copies: int
    available: int


class ChatIn(Request):
    question: str = Field(min_length=2, max_length=1000)


class ChatOut(BaseModel):
    answer: str


class DocumentOut(BaseModel):
    id: str
    filename: str
    chunks: int
