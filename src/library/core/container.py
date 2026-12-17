from ..answers.ask import AskService
from ..answers.llm import LLMProvider
from ..answers.loader import load_prompt
from ..ingestion.files import FileStore
from ..ingestion.registry import Registry
from ..ingestion.ingestion import IngestionService
from .config import Settings


class Container:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.registry = Registry(settings.data_dir / "library.db")
        self.store = FileStore(settings.data_dir / "uploads")
        self.ingestion = IngestionService(settings, self.registry, self.store)
        self.ask = AskService(self.registry, LLMProvider(settings), load_prompt("librarian"))
