import re


def clean(text: str) -> str:
    text = re.sub(r"[ \t]+", " ", text.replace("\x00", ""))
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()
