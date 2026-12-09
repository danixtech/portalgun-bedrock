# PortalGun Bedrock compatibility

Bedrock resource pack and Geyser item mappings for the FentisDev/PortalGun plugin on Paper. The baseline comes from the original GeyserMC Rainbow export recorded in commit `d9c5e18`. The Atlas pose in that commit is the baseline. The manifest retains version `0.0.4` from the checkout so version numbering can continue forward. The mapping source is the fixed format-2 JSON in `custom_mappings/geyser_item_mappings.json`.

The pack retains Rainbow's attribution in its manifest. The baseline commit contains no asset license or notice file. Preserve any notices supplied with future source assets. [FentisDev/PortalGun](https://github.com/FentisDev/PortalGun) · [GeyserMC/Rainbow](https://github.com/GeyserMC/Rainbow)

## Build

Run from the repository root with Python 3.

```sh
python3 scripts/build.py
```

The build checks JSON and pack references and writes `dist/portalgun.zip` with `manifest.json` at the ZIP root. It also copies the fixed mapping to `dist/geyser_item_mappings.json`. Git ignores `dist/`. The GitHub Actions Build workflow runs the same command and uploads both files as the `portalgun-bedrock` artifact.

In the repository's **Actions** tab, open a successful **Build** run and download **portalgun-bedrock** from **Artifacts** on the run summary. Extract the downloaded artifact, then install `portalgun.zip` and `geyser_item_mappings.json` in the separate Geyser directories below. Keep `portalgun.zip` intact.

## Install on Paper with Geyser-Spigot

| Build output | Destination relative to the Paper server |
| --- | --- |
| `dist/portalgun.zip` | `plugins/Geyser-Spigot/packs/portalgun.zip` |
| `dist/geyser_item_mappings.json` | `plugins/Geyser-Spigot/custom_mappings/geyser_item_mappings.json` |

Use the data directory created by your Geyser installation. Confirm `enable-custom-content: true` in Geyser's configuration. Replace the previous PortalGun pack and mapping with the pair from the same build, then restart Paper when ready and reconnect the Bedrock client. [Geyser custom-item setup](https://geysermc.org/wiki/geyser/custom-items/)

## Test the Atlas first-person pose

1. On a test branch, edit `pack/animations/geyser_mc.item_portal_gun_atlas.animation.json` under `animations` → `animation.geyser_mc.item_portal_gun_atlas.hold_first_person` → `bones` → `bone`. Change one X, Y or Z component of `rotation` (degrees) or `position` per test. Keep the other components and scale constant.
2. For every deployed test, bump both `header.version` and `modules[0].version` in `pack/manifest.json` to the same three-integer version. Use a version higher than any installed test with these UUIDs, for example `[0, 0, 5]` after `[0, 0, 4]`. Keep the header and resource module UUIDs unchanged.
3. Commit the pose and version together, then build from that clean revision. Record the full SHA from `git rev-parse HEAD`, the manifest version and the axis/value change beside each screenshot. For example, use `atlas-first-person_v0.0.5_<short-sha>.png` and record the full SHA in its caption. Use the same view and held item across tests.
4. Install the matching artifact pair manually. To return to an earlier pose, rebuild it at a new version so Bedrock sees the replacement.

## Cosmic Code Flow

This checkout uses the adjacent Star Bazaar Cosmic Code Flow lifecycle as its reference. Intake and discovery establish the work scope and source revision. Stabilization uses the local build and GitHub Actions artifacts. Review uses the build results and, for pose changes, the commit/version screenshot record. Release is a manual installation of a selected artifact pair. Record continuity in the ignored local handoff.

Use GitHub issues for work items, milestones for release groupings, and pull requests for review.
