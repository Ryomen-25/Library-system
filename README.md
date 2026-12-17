# Library Management System

```bash
uv sync
cp .env.example .env      # choose LLM_PROVIDER, set its key and model
uv run library add book.pdf --title "Clean Code" --author "Martin" --copies 3
uv run library list
uv run library borrow 1 "Mohamed"
uv run library return 1
uv run library ask "Which book talks about naming?"
uv run library serve      # API docs: http://127.0.0.1:8000/docs
uv run pytest
```

Layers (in `src/library/`): `interfaces` (CLI, HTTP API), `core` (settings, wiring, errors, logging),
`ingestion` (upload, chunking, SQLite registry), `answers` (retrieval, prompt, LLM).

The API has no authentication: keep it local until you add it.
