<p align="center"><img src="branding/logo.png" width="112" alt="Integrity Client logo"></p>

# Integrity Client

Integrity Client is a Minecraft client rebuilt from the ground up in Rust, forked from [Torch Client](https://github.com/torch-client/torch-client). No JVM, a third of the memory, and twice the frame performance of the vanilla Java client.

This fork keeps Torch's game engine and adds its own branding, its own config/cache folders (`integrity-client`), update endpoints for this repository, and a DNS resolver fix that prefers IPv4 when a hostname has both A and AAAA records. See [INTEGRITY-CHANGES.md](INTEGRITY-CHANGES.md) for the full list of changes from upstream.

**Supported versions:** `26.3`, `26.2`, `26.1`, and `1.21.11`. One build joins all of them; there is no separate install per version.

> [!WARNING]
> Integrity Client is in early development. Some features are missing and things will break. [Report a bug or suggest a feature](https://github.com/kevanrafa/Integrity-client/issues/new/choose).

## Download

Prebuilt Integrity Client builds for Windows, Linux, Android, and the web are on the [releases page](https://github.com/kevanrafa/Integrity-client/releases). The Windows and Linux downloads are portable ZIPs, Android is an arm64 APK, and the web builds are single-file HTML files. There is no Windows installer yet.

You can also build from source below. Upstream Torch Client builds are on the [Torch releases page](https://github.com/torch-client/torch-client/releases), but they are not Integrity Client and do not include this fork's fixes.

## Build from source

```sh
git clone https://github.com/kevanrafa/Integrity-client.git
cd integrity-client
cargo build --release --features click_gui,shader_support,audio,explore_modrinth,lua_mods,tutorial,seed_cracker
```

On Windows the executable is `target\release\integrity-client.exe`.

See [CONTRIBUTING.md](.github/CONTRIBUTING.md#feature-system) to find out more about the project's Cargo features.

## Linux persistence

If `XDG_CONFIG_HOME` exists, it will save there; otherwise, override the `MC_CLIENT_CONFIG_DIR` env var (default value `/tmp/integrity-client`) to properly persist in a folder.

## FAQ

<details>
<summary>Why can't I connect to one server while others work?</summary>

Check whether the server address and port are right, and look up the hostname with DNS-over-HTTPS. If your ISP intercepts normal DNS (for example, redirecting lookups to a block page), the hostname can resolve to the wrong IP even though the server is online. Use a clean DNS resolver or add the server's real IP to your system's hosts file.
</details>

<details>
<summary>How do I enable shaders?</summary>

Go to:

`Video Settings -> Shaders -> Toggle On`

</details>

<details>
<summary>Why can't I use the ClickGUI?</summary>

Make sure you downloaded a release with `clickgui` in the file name. Builds without it do not include the ClickGUI.

</details>

<details>
<summary>Edit HUD or mobile controls</summary>
Go into `Options -> Manage Storage -> restart tutorial` or on mobile:<br>
  `Options -> Controls -> Edit control layout`
</details>

<details>
<summary>Asset issues</summary>
Go into `Options -> Manage Storage -> Reinstall Missing Assets` or import assets if on an HTML release.
</details>

<details>
<summary>How to use Litematica?</summary>
ClickGUI -> mods at the top<br>
Press explore mods<br>
Install "litematica"<br>
Go to "Modules"<br>
Enable "Litematica" module<br>
Press Open, next to menu while in a world<br>
Click load...<br>
Load `.schem` or `.litematica` model and it will render into the world<br>
</details>

<details>
<summary>How to do X with HUD (e.g., remove coordinates)?</summary>
Press Escape -> Options -> Edit HUD...<br>
Drag and right click element to open delete menu<br>
</details>

## License

[GNU Affero General Public License v3.0 or later](LICENSE)

All of Integrity Client's own code is under the AGPL, as is the upstream Torch Client code it is based on, including Torch's [changes to the crates in `vendor/`](vendor/LICENSE-torch-changes.md). Integrity Client's modifications are described in [INTEGRITY-CHANGES.md](INTEGRITY-CHANGES.md).

These notices cover only the third-party code named beside them:

| Code | Notice |
| --- | --- |
| upstream azalea, in `vendor/azalea` | [MIT](vendor/azalea/LICENSE.md) |
| upstream bevy_camera, in `vendor/bevy_camera` | [MIT](vendor/bevy_camera/LICENSE-MIT) or [Apache-2.0](vendor/bevy_camera/LICENSE-APACHE) |
| upstream mlua and mlua-sys, in `vendor/mlua` and `vendor/mlua-sys` | [MIT](vendor/mlua/LICENSE) |
| upstream Luau, in `vendor/mlua-sys/luau` | [MIT](vendor/mlua-sys/luau/LICENSE) |
| upstream simdnbt, in `vendor/simdnbt` | [MIT](vendor/simdnbt/LICENSE) |
| AMD FSR 1, in `src/gui/fsr.wgsl` only | [MIT](src/gui/LICENSE-fsr) |
| `src/modules/extra_hud/warn.png` only | [MIT](src/modules/extra_hud/LICENSE-armor-hud) |

Integrity Client is not affiliated with Mojang Studios or Microsoft, and is not affiliated with or endorsed by the Torch Client project. Integrity Client does not distribute Mojang's assets; all are downloaded at runtime.
