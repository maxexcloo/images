# syntax=docker/dockerfile:1
FROM python:3.15.3-slim-trixie AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

FROM base AS build
WORKDIR /app
COPY --from=upstream / /app/
RUN python3 -m unittest discover -s tests

FROM base AS runtime
ENV BIND=0.0.0.0 \
    DB=/var/lib/illuminate/history.db \
    PORT=8001
RUN apt-get update -o APT::Update::Error-Mode=any \
    && apt-get install --no-install-recommends -y ipmitool pciutils \
    && rm -rf /var/lib/apt/lists/*
# Debian's pci.ids lacks newer GPUs such as the Radeon AI PRO R9700; keep it if the download fails.
RUN python -c "import urllib.request; urllib.request.urlretrieve('https://pci-ids.ucw.cz/v2.2/pci.ids', '/tmp/pci.ids')" \
    && [ "$(wc -l < /tmp/pci.ids)" -gt 30000 ] && mv /tmp/pci.ids /usr/share/misc/pci.ids || true
WORKDIR /app
COPY --from=build /app/LICENSE /app/
COPY --from=build /app/illuminate /app/illuminate
# Runs as root to read the root-only RAPL energy counters.
CMD ["python", "-m", "illuminate"]
