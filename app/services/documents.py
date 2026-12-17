import json
import re
from pathlib import Path
from uuid import uuid4

import pymupdf
import structlog

from app.core.errors import FileTooBig, FileTypeNotAllowed, UnreadableFile

ALLOWED = {".pdf", ".txt", ".md"}


def load(data: bytes, ext: str) -> list[tuple[str, str]]:
    """Return (location, text) pairs: a page for PDF, a section for Markdown."""
    if ext == ".pdf":
        try:
            with pymupdf.open(stream=data, filetype="pdf") as pdf:
                return [(f"page {i}", page.get_text()) for i, page in enumerate(pdf, 1)]
        except Exception as e:
            raise UnreadableFile("The PDF could not be read.") from e
    text = data.decode("utf-8-sig")
    if ext == ".txt":
        return [("document", text)]
    parts = re.split(r"(?m)^(?=#{1,6} )", text)
    return [(p.splitlines()[0].lstrip("# "), p) for p in parts if p.strip()]


def clean(text: str) -> str:
    text = re.sub(r"[^\S\n]+", " ", text.replace("\x00", ""))
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()


def chunk(text: str, size: int, overlap: int) -> list[str]:
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        if start + size >= len(text):
            break
        start += size - overlap
    return chunks


class DocumentService:
    def __init__(self, data_dir: Path, max_bytes: int, size: int, overlap: int):
        self.uploads, self.chunks = data_dir / "uploads", data_dir / "chunks"
        self.uploads.mkdir(parents=True, exist_ok=True)
        self.chunks.mkdir(parents=True, exist_ok=True)
        self.max_bytes, self.size, self.overlap = max_bytes, size, overlap

    def ingest(self, filename: str, data: bytes) -> dict:
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED:
            raise FileTypeNotAllowed(f"{filename}: only PDF, TXT and MD are allowed.")
        if len(data) > self.max_bytes:
            raise FileTooBig(f"{filename}: the file is too big.")
        # the first bytes must match the extension
        if ext == ".pdf":
            if not data.startswith(b"%PDF-"):
                raise FileTypeNotAllowed(f"{filename}: this is not a real PDF.")
        else:
            try:
                if b"\x00" in data:
                    raise UnicodeError
                data.decode("utf-8-sig")
            except UnicodeError:
                raise FileTypeNotAllowed(f"{filename}: this is not a UTF-8 text file.") from None

        pieces = [
            {"source": filename, "location": where, "text": piece}
            for where, text in load(data, ext)
            for piece in chunk(clean(text), self.size, self.overlap)
        ]
        if not pieces:
            raise UnreadableFile(f"{filename}: no text found (a scanned PDF?).")

        doc_id = uuid4().hex  # never use the user's file name on disk
        (self.uploads / f"{doc_id}{ext}").write_bytes(data)
        (self.chunks / f"{doc_id}.json").write_text(json.dumps(pieces, ensure_ascii=False), encoding="utf-8")
        structlog.get_logger().info("document_ingested", id=doc_id, chunks=len(pieces))
        return {"id": doc_id, "filename": filename, "chunks": len(pieces)}
