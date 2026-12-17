from enum import StrEnum


class LogLevel(StrEnum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class DocType(StrEnum):
    PDF = ".pdf"
    TXT = ".txt"
    MD = ".md"


class Role(StrEnum):
    SYSTEM = "system"
    USER = "user"


class Provider(StrEnum):
    OPENAI = "openai"
    GROQ = "groq"
    GEMINI = "gemini"
    OPENROUTER = "openrouter"
    OLLAMA = "ollama"
