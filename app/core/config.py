from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")

    llm_base_url: str
    llm_api_key: SecretStr
    llm_model: str
    llm_timeout_seconds: float = Field(30, gt=0)
    data_dir: Path = BASE_DIR / "data"
    max_upload_mb: int = Field(5, gt=0, le=50)
    chunk_size: int = Field(800, ge=200)
    chunk_overlap: int = Field(120, ge=0)

    @model_validator(mode="after")
    def check_overlap(self):
        if self.chunk_overlap >= self.chunk_size // 2:
            raise ValueError("CHUNK_OVERLAP must be less than half of CHUNK_SIZE")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
