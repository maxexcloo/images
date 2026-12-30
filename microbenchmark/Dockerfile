# syntax=docker/dockerfile:1
FROM node:26.15.1-trixie-slim AS node
FROM python:3.15.3-slim-trixie AS base
# Tasks compile and run C++, Go, Rust and TypeScript; Debian's nodejs is too old to run TypeScript directly.
RUN apt-get update -o APT::Update::Error-Mode=any \
    && apt-get install --no-install-recommends -y g++ golang-go rustc \
    && rm -rf /var/lib/apt/lists/*
COPY --from=node /usr/local/bin/node /usr/local/bin/node

FROM base AS build
WORKDIR /app
COPY --from=upstream / /app/
# The renamed test needs a 7.5x speed-up from the build machine, which GitHub's runners do not reach.
RUN sed -i 's/def test_ml_kernel_opt_cpp_speedup_and_starter_failure/def skip_ml_kernel_opt_cpp_speedup_and_starter_failure/' tests/test_v3_polyglot_ml.py \
    && python -m unittest discover -s tests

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
