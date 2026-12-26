# syntax=docker/dockerfile:1
# check=skip=InvalidDefaultArgInFrom
ARG UPSTREAM_REFERENCE
FROM bitxeno/atvloadly:${UPSTREAM_REFERENCE}
ENV SERVICE_PORT=5533
# The upstream image leaves /tmp unwritable by apt's unprivileged helper.
RUN chmod 1777 /tmp \
    && sed -i 's|http://|https://|g' /etc/apt/sources.list \
    && apt-get update -o APT::Update::Error-Mode=any \
    && DEBIAN_FRONTEND=noninteractive apt-get install --no-install-recommends -y \
        avahi-daemon dbus \
    && rm -rf /var/lib/apt/lists/*
COPY config.yaml /keep/config.yaml
COPY --chmod=755 start.sh /usr/local/bin/start-atvloadly
ENTRYPOINT ["/usr/local/bin/start-atvloadly"]
