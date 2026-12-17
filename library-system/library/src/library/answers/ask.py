import math
import re
from collections import Counter

from ..core.enums import Role


def words(text: str) -> list[str]:
    return re.findall(r"\w{2,}", text.lower())


class AskService:
    def __init__(self, registry, llm, prompt: str):
        self.registry, self.llm, self.prompt = registry, llm, prompt

    def retrieve(self, question: str, k: int = 4) -> list[dict]:
        docs = [(c, Counter(words(c["title"] + " " + c["text"]))) for c in self.registry.chunks()]
        df = Counter(w for _, tf in docs for w in tf)
        q = set(words(question))
        scored = [(sum(math.log(1 + len(docs) / df[w]) * tf[w] / (tf[w] + 1.5) for w in q if w in tf), c)
                  for c, tf in docs]
        return [c for s, c in sorted(scored, key=lambda x: -x[0])[:k] if s > 0]

    def ask(self, question: str) -> dict:
        hits = self.retrieve(question)
        catalog = "\n".join(f"- {b['title']} by {b['author'] or 'unknown'}: {b['available']}/{b['copies']} available"
                            for b in self.registry.books())
        excerpts = "\n\n".join(f"[{h['title']}] {h['text']}" for h in hits)
        answer = self.llm.complete([
            {"role": Role.SYSTEM, "content": self.prompt},
            {"role": Role.USER, "content": f"Catalog:\n{catalog}\n\nExcerpts:\n{excerpts}\n\nQuestion: {question}"},
        ])
        return {"answer": answer, "sources": sorted({h["title"] for h in hits})}
