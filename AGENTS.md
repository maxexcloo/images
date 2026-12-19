# Project Guidance

- Active recipes are directories containing a `source.json` (which also owns `architectures` overrides). Directory names are GHCR package names (`ghcr.io/maxexcloo/<name>`); keep them stable.
- Prefer stock upstream container images over custom recipes. Only add local patches or dependency overrides for demonstrated functional issues, not vulnerability-scan findings.
- Verify locally with `mise run check`. Verify recipe builds and build-time tests with the [Container workflow](.github/workflows/container.yaml), where PRs and branch dispatches build without publishing. Verify live macOS deployments as described in [`macos/README.md`](macos/README.md#verification).
