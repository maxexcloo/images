# syntax=docker/dockerfile:1
FROM ghcr.io/astral-sh/uv:0.14.0 AS uv
FROM python:3.15.3-slim-trixie AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    QT_QPA_PLATFORM=offscreen
RUN apt-get update -o APT::Update::Error-Mode=any \
    && apt-get install --no-install-recommends -y \
        fonts-dejavu-core libdbus-1-3 libegl1 libfontconfig1 libfreetype6 libgl1 \
        libglib2.0-0 libportaudio2 libudev1 libusb-1.0-0 libxkbcommon0 \
    && rm -rf /var/lib/apt/lists/*

FROM base AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy
RUN apt-get update -o APT::Update::Error-Mode=any \
    && apt-get install --no-install-recommends -y \
        build-essential libudev-dev libusb-1.0-0-dev pkg-config \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=upstream / /app/
# Upstream ships no uv.lock, so the final sync has no reviewed lockfile for --locked to enforce.
RUN uv sync --extra dev --no-editable \
    && .venv/bin/pytest -q -o addopts= tests/test_led_segment.py tests/test_led_send.py tests/test_led_settings_commands.py tests/test_settings_schema_migration.py \
    && uv sync --no-dev --no-editable

FROM base AS runtime
ENV HOME=/data \
    PATH=/app/.venv/bin:$PATH
COPY --from=build /app/.venv /app/.venv
WORKDIR /data
RUN trcc --help
ENTRYPOINT ["trcc"]
CMD ["daemon"]
