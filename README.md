# pong-kernel

My own build of the kernel for my Nothing Phone (2) ("pong"), from fully pinned sources: `android12-5.10-lts`
(`5.10.276`), BakaSU + susfs, as an AnyKernel3 zip. Phase 1 rebuilt WildKernels r22 (`5.10.269-android12-2026-10`).
Later phases tune it, in this order of priority: **battery, security, root hiding**. Nothing that weakens hiding or
security goes in for a battery gain.

The build orchestration is a snapshot of [WildKernels/GKI_KernelSU_SUSFS](https://github.com/WildKernels/GKI_KernelSU_SUSFS)
at `21ebc27`; see [UPSTREAM.md](UPSTREAM.md) for what was removed and how every action is pinned.

## Build

Actions → **Build pong kernel** → Run workflow (or `gh workflow run pong.yml`). It takes about an hour.
The zip appears as the run's artifact `…-AnyKernel3`. The artifact `…-ABI` holds `Module.symvers`, `vmlinux.symvers`
and the real `built.config`, to check the phone's vendor modules against the build offline.

The build fails if a symbol CRC differs from the stock GKI ABI (`abi-gate`) or if a requested option is missing from
the real config (`verify-fragment`), for example `CONFIG_USB_CONFIGFS_F_HID` or
`CONFIG_KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS`. An `lts` build is stamped with the 5th of the month it is built in.

## Pinned sources

| Part | Commit |
|---|---|
| Upstream build path | `21ebc274ab14b7f8bad607614ddbd6f35f136cac` |
| kernel/common android12-5.10-lts (5.10.276) | `5d61024e7d2e8ef69dfa5406dd20dc91c28b7f95` |
| BakaSU | `3048ad8f707e6b72bb9f49da910a1a8e703f085a` |
| susfs gki-android12-5.10 (v2.4.0) | `6f9968f20f0afa11a21f40ed159262c3b3881c73` |
| NoMount | `3c8e224d3ff47da40d223bd6c9cd2957a97ed208` |
| Baseband-guard | `48d9fdea643bcb41d204541400e9d8656b97a54f` |
| kernel_patches | `b261b9ed5404280df2fe545f0d7dc07d5852290e` |
| DroidSpaces | `0595f961392fe755ef0da6dacc592064d41cc3a7` |
| AnyKernel3 gki-2.0 | `e1e9dce98430c5c6f231f7094a8c7f4ecaf50948` |

`ci/check_pins.py` (run on every push by **Check pins**) fails if any action or source stops being pinned, or if a
key, keybox or certificate file appears. This repo is public: secrets never go here.

## Verify a build on the phone

Download the zip into a new, empty directory, then:

```sh
sh tools/verify.sh <zip>
```

It reads the zip without running anything from it and checks whether it is the kernel already running, so a new
version reports `DIFFERENT` until it is installed. Three checks:

1. **Version string** built == running (`/proc/version`): toolchain, branding and build stamp.
2. **Embedded config** == `/proc/config.gz`. On this phone both are the *stock GKI config shown for hiding*
   (it has no `CONFIG_KSU`), so this only proves the shown config, not KSU/susfs/BBG. The build embeds the
   committed `config/stock_defconfig` (taken from the phone) instead of downloading Google's newest one.
3. **pkt check**: the real proof is pkt's "identical to the kernel already running" (same Image sha256), printed
   as `IDENTICAL`. Any other REJECT fails; pkt not finishing is an error.

Allowed config differences, each with a reason, live in `ci/allowed-config-diff.txt` (empty today).

Baseline (2026-11-13): the official r22 zip gives same version, `SAME` config (5426 lines) and `IDENTICAL`.

## Flashing

Not part of this repo. Never flash without `~/.claude/scripts/boot-backup.sh` verifying first, and only through
`pkt` to the inactive slot, with an explicit OK for that flash.

## Tests

```sh
python3 -m unittest ci/test_check_pins.py
sh tools/test_verify.sh
```
