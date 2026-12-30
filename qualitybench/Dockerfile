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
ENV HOME=/data \
    PATH=/app/.venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    QUALITYBENCH_HOME=/data/cache/qualitybench \
    QUALITYBENCH_NO_UPDATE_CHECK=1 \
    XDG_CACHE_HOME=/data/cache
# QualityBench installs its harness environments into /data on first use with uv and git.
RUN apt-get update -o APT::Update::Error-Mode=any \
    && apt-get install --no-install-recommends -y git \
    && rm -rf /var/lib/apt/lists/*
COPY --from=uv /uv /usr/local/bin/uv
COPY --from=build /app/.venv /app/.venv
RUN useradd --no-create-home --uid 1000 qualitybench \
    && mkdir /data && chown qualitybench:qualitybench /data
USER qualitybench
WORKDIR /data
RUN qualitybench --help
ENTRYPOINT ["qualitybench"]
CMD ["--help"]
