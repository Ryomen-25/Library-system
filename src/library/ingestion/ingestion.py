from pathlib import Path

from ..core.errors import LibraryError
from ..core.logging import event
from .chunking import chunk
from .cleaning import clean
from .file_checks import validate
from .loaders import load_text


class IngestionService:
    def __init__(self, settings, registry, store):
        self.settings, self.registry, self.store = settings, registry, store

    def ingest(self, filename: str, data: bytes, title: str = "", author: str = "", copies: int = 1) -> int:
        kind = validate(filename, data, self.settings.max_upload_mb)
        chunks = chunk(clean(load_text(data, kind)))
        if not chunks:
            raise LibraryError("No text found (scanned PDF?)")
        saved = self.store.save(filename, data)
        book_id = self.registry.add(title or Path(filename).stem, author, saved, copies, chunks)
        event("ingested", book_id=book_id, chunks=len(chunks))
        return book_id
