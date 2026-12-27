# Integrity Client changes

Integrity Client is a fork of
[Torch Client](https://github.com/torch-client/torch-client) (commit
`e7ef7a6d65260de8155b58a80474a42c837fafff`, release 0.1.17).

The original Torch Client code and Torch's changes to the crates in `vendor/`
are licensed under the GNU Affero General Public License, version 3 or later,
and that license continues to apply. Modifications made for Integrity Client
are likewise licensed under AGPL-3.0-or-later. Copyright in the original work
remains with the Torch Client authors; see `LICENSE`,
`vendor/LICENSE-torch-changes.md`, and the third-party notices in `README.md`.

## Changes from upstream

- Rebranded the application as Integrity Client:
  - Cargo package `integrity-client`, library `integrity_client`.
  - Window title, CLI help, dialogs, log/export headers, replay metadata
    generator, benchmark title, and user-facing English/Russian strings.
  - The built-in shader preset's display name is "Integrity Vibrant" (its
    internal `torch_vibrant` id and source folder are kept for compatibility).
  - Windows/web/Android launcher icon and Android package
    `com.integrityclient.game`.
  - Brand artwork replaces the initial placeholder shield icon:
    `branding/logo.svg` is the source emblem, `branding/logo.png` is the
    rounded app icon, `branding/logo-lockup.png` adds the wordmark shown
    at the top left of the title screen, and `branding/credits.png`
    (derived from `branding/credits-source.png`) is shown on the credits
    screen. `tools/gen_branding.py` regenerates the icons and UI art.
  - Config, cache, temporary, and storage folders use `integrity-client`.
  - New fork documentation in `README.md` and Fastlane metadata.
- DNS fix in `vendor/azalea/azalea-protocol/src/resolve.rs`:
  `resolve_ip_without_redirects` now prefers the first IPv4 result when a
  hostname returns both A and AAAA records. Previously it used whatever record
  the resolver returned first, which failed with "unreachable network" on
  IPv4-only networks when an AAAA record came first. Added unit tests for the
  address selection.
- Update checking and self-update now target
  `https://github.com/kevanrafa/Integrity-client` instead of the Torch
  repository, and self-update asset names use `integrity-client-`.
- Issue-report links, crash report links, and the Modrinth API user agent now
  refer to the Integrity Client fork.
- In-app Credits link to this fork and to upstream Torch Client for attribution
  instead of Torch's website and community links.

## Compatibility notes

- The native replay format keeps the `.torchreplay` extension and the internal
  `Torch` format name so existing replays keep opening.
- Lua mods keep the `torch.*` API namespace so existing mods keep working.
- Asset exchange files keep the `.mcasset` format.
- The online mod catalog and "Explore mods" page still use Torch's hosted
  endpoints (`https://torchclient.com/mods-2026` and
  `https://torchclient.com/mods`) until Integrity Client has its own catalog
  host. The web-only "open the web page" fallbacks in
  `src/gui/worlds/install.rs` also still point at Torch's web player.
- Upstream Torch Client project files such as `vendor/LICENSE-torch-changes.md`
  and `src/gui/LICENSE-fsr` are left unchanged as required for license
  compliance.
