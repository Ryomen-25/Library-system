import os
from pathlib import Path

from dotenv import dotenv_values
from pydantic_settings import BaseSettings, SettingsConfigDict

from .enums import LogLevel, Provider


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    llm_provider: Provider = Provider.OLLAMA
    data_dir: Path = Path("data")
    log_level: LogLevel = LogLevel.INFO
    max_upload_mb: int = 20
    loan_days: int = 14

    def llm(self) -> tuple[str, str, str]:
        """(base_url, api_key, model) of the active provider."""
        env = {**dotenv_values(".env"), **os.environ}
        prefix = self.llm_provider.value.upper()
        return tuple(env.get(f"{prefix}_{k}") or "" for k in ("BASE_URL", "API_KEY", "MODEL"))
