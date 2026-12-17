import io

from pypdf import PdfReader

from ..core.enums import DocType
from ..core.errors import LibraryError


def load_text(data: bytes, kind: DocType) -> str:
    try:
        if kind is DocType.PDF:
            return "\n\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
        return data.decode("utf-8-sig")
    except Exception as e:
        raise LibraryError(f"Could not read file: {e}") from e
