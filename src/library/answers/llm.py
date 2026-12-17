import httpx

from ..core.errors import LLMError
from ..core.logging import event


class LLMProvider:
    """Any OpenAI-compatible chat completions server."""

    def __init__(self, settings):
        self.settings = settings

    def complete(self, messages: list[dict]) -> str:
        base, key, model = self.settings.llm()
        if not (base and model):
            raise LLMError("Set the provider's BASE_URL and MODEL in .env")
        try:
            r = httpx.post(f"{base.rstrip('/')}/chat/completions", timeout=120,
                           headers={"Authorization": f"Bearer {key}"},
                           json={"model": model, "messages": messages})
            r.raise_for_status()
            answer = r.json()["choices"][0]["message"]["content"]
        except (httpx.HTTPError, KeyError, IndexError, ValueError) as e:
            raise LLMError(f"LLM request failed: {e}") from e
        event("llm_call", model=model)
        return answer
