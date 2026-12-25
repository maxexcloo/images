# syntax=docker/dockerfile:1
FROM python:3.15.3-slim-trixie AS base

FROM base AS build
WORKDIR /app
COPY --from=upstream / /app/
RUN python -m unittest discover -s tests

FROM base AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    PYTHONUNBUFFERED=1
# Upstream has no licence file; its README states the licence.
COPY --from=build /app/README.md /app/
COPY --from=build /app/microbenchmark /app/microbenchmark
COPY source.json /app/
COPY microbenchmark.py /usr/local/bin/microbenchmark
RUN useradd --no-create-home --uid 1000 microbenchmark \
    && mkdir /data && chown microbenchmark:microbenchmark /data
USER microbenchmark
WORKDIR /data
RUN microbenchmark --help
ENTRYPOINT ["microbenchmark"]
CMD ["--help"]
