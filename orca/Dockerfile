# syntax=docker/dockerfile:1
FROM ghcr.io/linuxserver/baseimage-selkies:debiantrixie-68cf5ce6-ls156
ARG TARGETARCH
ARG UPSTREAM_REFERENCE
ENV TITLE=Orca
RUN curl -fsSLo /tmp/orca.deb "https://github.com/stablyai/orca/releases/download/${UPSTREAM_REFERENCE}/orca-ide_${UPSTREAM_REFERENCE#v}_${TARGETARCH}.deb" \
    && apt-get update -o APT::Update::Error-Mode=any \
    && DEBIAN_FRONTEND=noninteractive apt-get install --no-install-recommends -y /tmp/orca.deb git \
    && rm -rf /tmp/orca.deb /var/lib/apt/lists/*
COPY root/ /
