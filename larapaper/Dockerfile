# syntax=docker/dockerfile:1
# check=skip=InvalidDefaultArgInFrom
ARG UPSTREAM_REFERENCE
FROM ghcr.io/usetrmnl/larapaper:${UPSTREAM_REFERENCE}

USER root
RUN --mount=type=bind,source=patches,target=/patches \
    apk add --no-cache --virtual .patch-build patch \
    && su -s /bin/sh www-data -c 'patch --batch --forward --fuzz=0 -p1 -i /patches/firmware-catalogue.patch' \
    && apk del .patch-build

USER www-data
RUN DB_CONNECTION=sqlite DB_DATABASE=:memory: php artisan migrate --force --quiet \
    && php artisan view:cache --quiet \
    && php artisan view:clear --quiet
