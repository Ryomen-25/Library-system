from pathlib import Path
from uuid import uuid4


class FileStore:
    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True)

    def save(self, filename: str, data: bytes) -> str:
        name = f"{uuid4().hex[:8]}_{Path(filename).name}"
        (self.root / name).write_bytes(data)
        return name
