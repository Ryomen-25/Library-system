def chunk(text: str, size: int = 180, overlap: int = 30) -> list[str]:
    words = text.split()
    step = size - overlap
    return [" ".join(words[i : i + size]) for i in range(0, max(len(words) - overlap, 1), step) if words]
