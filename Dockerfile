# Review API image. Build from the repository root: docker build --build-arg APP_VERSION=0.1.0 -t callqa-api .
FROM python:3.12-slim

ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    APP_ENV=production \
    API_HOST=0.0.0.0 \
    DATA_DIR=/app/data

COPY --from=ghcr.io/astral-sh/uv:0.12.23 /uv /usr/local/bin/uv

WORKDIR /app
COPY pyproject.toml uv.lock .python-version ./
COPY shared shared
COPY ingest ingest
COPY engine engine
COPY synth synth
COPY api api
COPY rubrics rubrics
RUN uv sync --frozen --no-dev \
    && useradd --create-home --uid 10001 app \
    && mkdir -p /app/data \
    && chown app /app/data

USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"]
CMD ["uv", "run", "--no-sync", "python", "-m", "callqa_api", "serve"]
