# Images

Container images for my own infrastructure, built from pinned upstream
applications and published under `ghcr.io/maxexcloo`.

## Images

| Image          | Upstream                                                                                    | Runtime                                                                                                                               |
| -------------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| Atvloadly      | [bitxeno/atvloadly](https://github.com/bitxeno/atvloadly)                                   | Root service on port 5533, localhost unless `LISTEN_ADDR` is set; mount persistent data at `/data`; host networking for LAN discovery |
| BetterBench    | [GGZ14/BetterBench](https://github.com/GGZ14/BetterBench)                                   | Non-root CLI; mount writable results at `/data`                                                                                       |
| Illuminate     | [Cotyledon-Labs/Illuminate](https://github.com/Cotyledon-Labs/Illuminate)                   | Root dashboard on port 8001; mount persistent data at `/var/lib/illuminate`; host PID namespace for the settings log                  |
| macOS          | [steelbrain/reims-vgpu](https://github.com/steelbrain/reims-vgpu)                           | AMD64 KVM VM with native Reims graphics and Selkies HTTPS streaming on port 8080; persist `/storage`                                  |
| microBenchmark | [Code000-211/microBenchmark](https://github.com/Code000-211/microBenchmark)                 | Non-root CLI; mount writable results at `/data`                                                                                       |
| QualityBench   | [launch80/QualityBench](https://github.com/launch80/QualityBench)                           | Non-root CLI; mount writable cache/results at `/data`                                                                                 |
| TRCC           | [Lexonight1/thermalright-trcc-linux](https://github.com/Lexonight1/thermalright-trcc-linux) | Headless cooler daemon; mount writable `/data`, host `/sys` read-only and `/dev/bus/usb` with device access                           |

Atvloadly also needs `seccomp=unconfined` for the upstream signing tools.
QualityBench downloads its task environments and datasets to `/data` on first use.
Pass `--sandbox native` to `setup` and `run` for code tasks, as the image has no
Docker or Podman.
microBenchmark's `run` command joins upstream's generate, run and report steps and
runs model-written code inside the container.
TRCC stores its configuration at `/data/.trcc/trcc.json`.

The [macOS guide](macos/README.md) covers Linux and TrueNAS setup.

## Development

Install the [shared Mise configuration](https://github.com/maxexcloo/dotfiles#shared-tools--tasks)
before running local Mise tasks.

Check repository configuration:

```sh
mise run check
```

## Publishing

Pushes to `main` publish changed recipes. To rebuild manually, run the
[Container workflow](.github/workflows/container.yaml) on `main` with `image` set
to a recipe name or `all`.

Tags include `latest`, `sha-<build-commit>` and, for recipes that set an
upstream release, `<release>-<workflow-run-number>` (for example `v1.2.3-42`).
Only `latest` moves. Pin deployed images by release or `sha-` tag.

Radiance MX (`ghcr.io/maxexcloo/radiance-mx`) is not a recipe: the
[Radiance MX workflow](.github/workflows/radiance-mx.yaml) builds it from a pinned
Codeberg commit in split jobs, as one job cannot hold its compile.

The repository needs Write access under **Settings → Manage Actions Access** for
each existing GHCR package. Publishing uses `GITHUB_TOKEN`.

## Licence

AGPL-3.0 - see [LICENSE](LICENSE).
