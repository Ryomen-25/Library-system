from fastapi import FastAPI
from fastapi.responses import JSONResponse

from ..core.errors import LibraryError


def register(app: FastAPI) -> None:
    @app.exception_handler(LibraryError)
    def handle(_, e: LibraryError):
        return JSONResponse({"detail": str(e)}, status_code=e.status)
