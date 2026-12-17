"""The only file that turns errors into HTTP."""
import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.core import errors as e

STATUS = {
    e.BookNotFound: 404, e.LoanNotFound: 404, e.NoCopies: 409, e.LoanLimit: 409,
    e.AlreadyConfirmed: 409, e.FileTooBig: 413, e.FileTypeNotAllowed: 415,
    e.UnreadableFile: 422, e.LLMFailed: 502, e.LLMTimeout: 504,
}


def reply(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status)


def register_errors(app: FastAPI) -> None:
    @app.exception_handler(e.LibraryError)
    def library(_: Request, exc: e.LibraryError):
        return reply(STATUS.get(type(exc), 500), exc.code, str(exc))

    @app.exception_handler(RequestValidationError)
    def invalid(_: Request, exc: RequestValidationError):
        msg = "; ".join(f"{'.'.join(map(str, x['loc']))}: {x['msg']}" for x in exc.errors())
        return reply(422, "invalid_input", msg)

    @app.exception_handler(HTTPException)
    def http(_: Request, exc: HTTPException):
        return reply(exc.status_code, "http_error", str(exc.detail))

    @app.exception_handler(Exception)
    def crash(_: Request, exc: Exception):
        structlog.get_logger().error("unhandled", error=type(exc).__name__)
        return reply(500, "internal_error", "Something went wrong.")
