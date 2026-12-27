# Packaging notes

Status as of 2026-12-27. These notes track the Windows compression and installer work.

## Current portable build

Local Windows MSVC release build, with the feature set from the README
(`click_gui,shader_support,audio,explore_modrinth,lua_mods,tutorial,seed_cracker`):

| Form | Size |
| --- | --- |
| Raw `integrity-client.exe` | 108,897,280 bytes (103.9 MiB) |
| ZIP (deflate, optimal) | 35,662,020 bytes (34.0 MiB) |
| ZIP via bsdtar | 34,195,461 bytes (32.6 MiB) |
| zstd `-19` | 24,196,204 bytes (23.1 MiB) |
| zstd `--ultra -22` | 23,192,547 bytes (22.1 MiB) |

The local MSVC binary has not been stripped. The release workflow builds
Windows with `x86_64-pc-windows-gnu` and runs `strip`, so its raw and
compressed sizes should be checked separately from the numbers above.

## Current release pipeline

`.github/workflows/build.yml` is triggered manually with `workflow_dispatch`.
By default it builds:

- Linux x86_64 desktop and desktop_clickgui ZIPs
- Windows x86_64 desktop and desktop_clickgui ZIPs
- Web `web`, `web_legit`, and `web_mobile` single-file HTML builds

Optional jobs build Linux arm64, macOS x86_64/arm64, and Android. The release
job creates `v<version>` with GitHub CLI and attaches all artifacts.

The self-updater in `src/client/self_update.rs` expects these ZIP asset names
to stay stable:

- `integrity-client-windows-x86_64.exe.zip`
- `integrity-client-clickgui-windows-x86_64.exe.zip`
- `integrity-client-linux-x86_64.zip`
- `integrity-client-clickgui-linux-x86_64.zip`

Keep shipping the portable ZIPs even after adding an installer, so existing
portable builds can still self-update.

## Published v0.1.17 release

The first GitHub Actions release completed successfully on 2026-12-24:
<https://github.com/kevanrafa/Integrity-client/releases/tag/v0.1.17>

| Asset | Size |
| --- | --- |
| `integrity-client-clickgui-linux-x86_64.zip` | 54,349,685 bytes (51.8 MiB) |
| `integrity-client-clickgui-windows-x86_64.exe.zip` | 57,303,242 bytes (54.6 MiB) |
| `integrity-client-html-beta.html` | 14,529,540 bytes (13.9 MiB) |
| `integrity-client-html-legit-beta.html` | 12,765,008 bytes (12.2 MiB) |
| `integrity-client-html-mobile-beta.html` | 14,166,750 bytes (13.5 MiB) |
| `integrity-client-linux-x86_64.zip` | 50,860,443 bytes (48.5 MiB) |
| `integrity-client-windows-x86_64.exe.zip` | 53,734,296 bytes (51.2 MiB) |

The Windows ZIPs include the singleplayer world DLL, unlike the local MSVC
binary measured above.

## Published v0.1.18 release

<https://github.com/kevanrafa/Integrity-client/releases/tag/v0.1.18>

Built by the Build workflow (`workflow_dispatch`, `android=true`, `draft=false`):

| Asset | Size |
| --- | --- |
| `integrity-client-android-arm64.apk` | 50,905,903 bytes (48.5 MiB) |
| `integrity-client-clickgui-linux-x86_64.zip` | 54,442,643 bytes (51.9 MiB) |
| `integrity-client-clickgui-windows-x86_64.exe.zip` | 57,371,839 bytes (54.7 MiB) |
| `integrity-client-html-beta.html` | 14,586,318 bytes (13.9 MiB) |
| `integrity-client-html-legit-beta.html` | 12,832,104 bytes (12.2 MiB) |
| `integrity-client-html-mobile-beta.html` | 14,241,027 bytes (13.6 MiB) |
| `integrity-client-linux-x86_64.zip` | 50,946,681 bytes (48.6 MiB) |
| `integrity-client-windows-x86_64.exe.zip` | 53,794,447 bytes (51.3 MiB) |

The Android APK is arm64-v8a only and is signed with the release keystore
stored in the repository secrets (`ANDROID_KEYSTORE_B64`, `ANDROID_KS_PASS`,
`ANDROID_KEY_PASS`, `ANDROID_KEY_ALIAS`). Keep a backup of that keystore and
its password outside the repository; it is required to sign future APK updates.

## Planned Windows installer

- Use Inno Setup (LZMA2 solid compression) to produce a single
  `IntegrityClient-Setup-<version>.exe`.
- Default to a per-user install under `%LOCALAPPDATA%\Programs\Integrity Client`
  so no administrator rights are needed.
- Add Start Menu and optional desktop shortcuts, an uninstaller, and optionally
  a `.torchreplay` file association.
- Keep user config and assets in `%LOCALAPPDATA%\integrity-client`; do not pack
  or overwrite them on upgrade/uninstall by default.
- Add a Windows CI job to compile the installer and upload it to the same
  release alongside the portable ZIPs.
- Test install, upgrade over an existing install, uninstall, first launch asset
  download, and the portable self-updater separately.
- Code signing is still needed to avoid SmartScreen warnings on downloaded
  installers; plan for a certificate later.

## Possible size reductions to evaluate

- Add release profile options such as `strip = "symbols"` and test
  `lto = "thin"` / `codegen-units = 1` (measure build time and runtime).
- Compare the stripped GNU Windows executable from CI with the local MSVC build
  before choosing the installer payload.
- Measure the Inno Setup LZMA2 output against the zstd and ZIP baselines above.
