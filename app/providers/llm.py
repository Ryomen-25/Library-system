import structlog
from openai import APITimeoutError, OpenAI, OpenAIError

from app.core.errors import LLMFailed, LLMTimeout

log = structlog.get_logger()


class LLMProvider:
    def __init__(self, base_url: str, api_key: str, model: str, timeout: float):
        self.model = model
        self.client = OpenAI(base_url=base_url, api_key=api_key, timeout=timeout, max_retries=1)

    def complete(self, system: str, user: str) -> str:
        try:
            reply = self.client.chat.completions.create(
                model=self.model,
                temperature=0,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
        except APITimeoutError as e:
            raise LLMTimeout("The model took too long to answer.") from e
        except OpenAIError as e:
            log.error("llm_failed", error=type(e).__name__)
            raise LLMFailed("The model could not be reached.") from e
        text = reply.choices[0].message.content if reply.choices else None
        if not text:
            raise LLMFailed("The model returned an empty answer.")
        return text

    def close(self) -> None:
        self.client.close()
