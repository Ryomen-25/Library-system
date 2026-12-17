from fastapi import APIRouter, Request

from ..schemas import AskRequest, AskResponse

router = APIRouter()


@router.post("/ask")
def ask(body: AskRequest, request: Request) -> AskResponse:
    return request.app.state.c.ask.ask(body.question)
