# syntax=docker/dockerfile:1
FROM ghcr.io/astral-sh/uv:0.14.0 AS uv
FROM python:3.15.3-slim-trixie AS base

FROM base AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy
WORKDIR /app
COPY --from=upstream / /app/
# Upstream ships no uv.lock, so the final sync has no reviewed lockfile for --locked to enforce.
RUN uv sync --extra dev --no-editable \
    && .venv/bin/pytest -q \
    && uv sync --no-dev --no-editable

FROM base AS runtime
ENV BETTERBENCH_HOME=/data \
    BETTERBENCH_NO_UPDATE_CHECK=1 \
    PATH=/app/.venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
COPY --from=build /app/.venv /app/.venv
RUN useradd --no-create-home --uid 1000 betterbench \
    && mkdir /data && chown betterbench:betterbench /data
USER betterbench
WORKDIR /data
RUN betterbench --help
ENTRYPOINT ["betterbench"]
CMD ["--help"]
