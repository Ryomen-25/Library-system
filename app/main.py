from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI

from app.api.errors import register_errors
from app.api.routes import router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.providers.llm import LLMProvider
from app.services.chat import ChatService
from app.services.documents import DocumentService
from app.services.loans import LoanService


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    s = get_settings()  # a missing setting stops the app here
    llm = LLMProvider(s.llm_base_url, s.llm_api_key.get_secret_value(), s.llm_model, s.llm_timeout_seconds)
    app.state.loans = LoanService(s.data_dir / "books.json")
    app.state.chat = ChatService(llm, s.data_dir / "docs")
    app.state.documents = DocumentService(
        s.data_dir, s.max_upload_mb * 1024 * 1024, s.chunk_size, s.chunk_overlap
    )
    structlog.get_logger().info("startup", model=s.llm_model)
    yield
    llm.close()


app = FastAPI(title="Library Assistant", lifespan=lifespan)
register_errors(app)
app.include_router(router)
