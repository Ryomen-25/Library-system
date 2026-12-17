from pathlib import Path

from ..core.enums import DocType
from ..core.errors import LibraryError


def validate(filename: str, data: bytes, max_mb: int) -> DocType:
    suffix = Path(filename).suffix.lower()
    if suffix not in [t.value for t in DocType]:
        raise LibraryError("Only PDF, TXT and MD files are supported")
    if not data or len(data) > max_mb * 1024 * 1024:
        raise LibraryError(f"File is empty or larger than {max_mb} MB")
    return DocType(suffix)
