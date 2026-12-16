# Project Guidance

## Build Ownership

- Active recipes have a `source.json`, which owns architecture overrides.
- Keep recipe-specific patches and patch helpers in that recipe's `patches/` directory.
- Prefer suitable upstream container images over custom builds.
- Use upstream dependencies when the image works. Add local patches or dependency overrides only to fix demonstrated functional issues, not solely to address vulnerability scan findings.
- Keep existing GHCR package names.
- Add or remove a recipe's `README.md` image row with the recipe.
- Keep `renovate.json5` managers generic: they discover every recipe's `source.json` pins.
- Set OCI labels in the workflow rather than through `docker/metadata-action`, which would give upstream applications this repository's licence, title and description.
- Keep CI rebuilding only changed recipes rather than every image, since the macOS build takes 16–27 minutes.

## Verification

Run `mise run fmt` before committing. Never build images locally; verify recipe changes, including their build-time tests, with the Container workflow, where pull requests and dispatches from a branch build without publishing. Verify macOS deployments as described in [`macos/README.md`](macos/README.md#verification).
