from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)


class AskResponse(BaseModel):
    answer: str
    sources: list[str]


class BorrowRequest(BaseModel):
    member: str = Field(min_length=1)


class Loan(BaseModel):
    loan_id: int
    due: str


class Health(BaseModel):
    status: str = "ok"
