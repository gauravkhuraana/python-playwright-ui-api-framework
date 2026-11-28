# Playwright image = OS + browsers. Keep its version equal to `playwright` in uv.lock.
FROM mcr.microsoft.com/playwright/python:v1.65.2-noble

COPY --from=ghcr.io/astral-sh/uv:0.13.10 /uv /uvx /bin/

ENV PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    APP_ENV=dev

WORKDIR /app

# Install dependencies first (cached until pyproject.toml / uv.lock change)
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-install-project

# Then the project itself
COPY . .
RUN uv sync --locked

CMD ["uv", "run", "pytest", "-m", "smoke", "-n", "auto"]
