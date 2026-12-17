"""Session 1: four attempts on the library domain. Run: uv run python scripts/s1_attempts.py"""
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"], timeout=30)
docs = [p.read_text(encoding="utf-8") for p in sorted(Path("data/docs").glob("*.md"))]


def ask(title: str, question: str, context: str = "") -> None:
    prompt = f"Library documents:\n{context}\n\nQuestion: {question}" if context else question
    reply = client.chat.completions.create(
        model=os.environ["LLM_MODEL"], messages=[{"role": "user", "content": prompt}]
    )
    print(f"\n=== {title} ===\n{reply.choices[0].message.content}")


question = "How much is the fine if my book is 5 days late, and are you open on Saturday?"
ask("1. No information", question)
ask("2. One document", question, docs[0])
ask("3. All documents", question, "\n".join(docs))
ask("4. Do something", "Borrow the book 'Clean Code' for me, member M-102.", "\n".join(docs))
