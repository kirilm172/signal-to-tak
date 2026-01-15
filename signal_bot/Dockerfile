FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim

# Create a non-root user
RUN groupadd --system --gid 999 nonroot \
    && useradd --system --gid 999 --uid 999 --create-home nonroot

# Set working directory and install dependencies
WORKDIR /app
COPY pyproject.toml uv.lock /app/
RUN uv sync --locked

COPY . /app

USER nonroot
ENTRYPOINT []
CMD ["uv", "run", "bot.py"]