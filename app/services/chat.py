from pathlib import Path

from app.providers.llm import LLMProvider

RULES = Path(__file__).resolve().parents[1] / "prompts" / "rules.md"


class ChatService:
    def __init__(self, llm: LLMProvider, docs_dir: Path):
        self.llm = llm
        self.rules = RULES.read_text(encoding="utf-8")
        self.documents = "\n\n".join(p.read_text(encoding="utf-8") for p in sorted(docs_dir.glob("*.md")))

    def answer(self, question: str) -> str:
        return self.llm.complete(self.rules, f"<documents>\n{self.documents}\n</documents>\n\n{question}")
