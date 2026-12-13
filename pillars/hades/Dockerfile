FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY hades/ hades/
COPY hades_api.py main.py ./

EXPOSE 8300
CMD ["/app/.venv/bin/uvicorn", "hades_api:app", "--host", "0.0.0.0", "--port", "8300"]
