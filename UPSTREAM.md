# Upstream base

This repo starts from a snapshot of [WildKernels/GKI_KernelSU_SUSFS](https://github.com/WildKernels/GKI_KernelSU_SUSFS)
at commit `21ebc274ab14b7f8bad607614ddbd6f35f136cac` (main, 2026-12-21). Upstream's own CI built
`android12-5.10-lts` with BakaSU green just before it, at `908a66ce`. The first snapshot was
`8d8e03391f26677b033d3c27face86a738a6a319` (tag `r22`, 2026-10-29T06:52:17Z). License: see `LICENSE` and
`THIRD_PARTY_NOTICES.md`. Upstream's README and docs are kept as `UPSTREAM-README.md` and `docs/upstream/`.

## Removed from the snapshot

| Path | Why |
|---|---|
| `.github/workflows/main.yml` | builds every family and flavor; replaced by `pong.yml` with one pinned target |
| `.github/workflows/{managers,release-from-run,sync-matrix,clear-cache,commit-status}.yml` | publishing, maintenance and bot workflows this repo does not run |
| `.github/scripts/telegram_digest.py` | posts to Telegram; this repo posts nowhere |
| `.github/actions/build-metadata/` and its step in `build.yml` | release-catalog JSON; it waits for the `NoMount-Metamodule` artifact, which only main.yml's module job builds, so every run failed after the kernel was done. The kernel-side NoMount patch stays |
| `.github/certs/` | module-signing certificate of another phone's ROM, read only by the android17-6.18 build |
| `.github/ISSUE_TEMPLATE/` | upstream's issue forms |

## Changed in the snapshot

| Where | What |
|---|---|
| `build.yml` | read-only token; runner `ubuntu-26.04` instead of `ubuntu-latest`; `HID` and `NetHunter` features (`.github/fragments/`); `…-ABI` artifact |
| `build.yml`, `prepare.yml` | `common_commit` and `bbg_commit` inputs, used by `download-kernel` and `bbg` to build exactly those commits |
| `build.yml`, `prepare.yml` | no `stock_config_artifact`: main.yml's `stock-configs` job is gone, `config/stock_defconfig` is embedded, and the build fails if that did not work |

## Action pins

Tags and branches resolved to commits on 2026-11-13 and kept for the 2026-12-24 snapshot; every `uses:` now names the commit, the tag stays as a comment.

| Was | Pinned to |
|---|---|
| `actions/checkout@v7` | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| `actions/setup-python@v7` | `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` |
| `actions/upload-artifact@v7` | `cf430e030ddbb5b0abf93d22962f4752f3646cd9` |
| `endersonmenezes/free-disk-space@v4` | `8b8cd4e2277836962939a8f3b4ea0ee4bc006156` |
| `jetsung/setup-zig@v0.0.4` | `ece60a5f01428e90311476245667dc49e3f84513` |
| `pierotofy/set-swap-space@master` | `fc79b3f67fa8a838184ce84a674ca12238d2c761` |
