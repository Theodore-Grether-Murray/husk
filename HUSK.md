# Husk

Husk is a fork of [BrowserOS](https://github.com/browseros-ai/BrowserOS), licensed AGPL-3.0 like
upstream. It keeps BrowserOS's and Chromium's credits. It is built as a rebranded BrowserOS neo
(`gn_product = "browserclaw"`) with Husk's own name, identity and endpoints. Design and plans
are in `docs/husk/`.

## Upstream base

- `upstream` = https://github.com/browseros-ai/BrowserOS
- Forked from `04b05b9700e526273fcb0aeddfad56c24e88b9f9` (upstream `main`, 2026-12-11 IST).
- Merge routine: `git fetch upstream && git merge upstream/main`. Conflicts should only appear in
  the files listed below.

## Husk-owned paths

- `packages/browseros/bos_build/products/husk/`
- `packages/browseros/chromium_files/products/husk/`
- `packages/browseros/resources/husk/`
- `packages/browseros/series_patches/husk/`
- `packages/browseros/tools/husk/`
- `docs/husk/`, `HUSK.md`

## Upstream files edited

| Path | Why |
|---|---|
| `packages/browseros/bos_build/core/products.py` | adds `HUSK_EXTENSION_ID` |
| `packages/browseros/bos_build/products/__init__.py` | registers `HUSK_PRODUCT` |
| `packages/browseros/bos_build/products/browserclaw/product.py` | `browserclaw-server` bundle also serves `husk` |
| `packages/browseros/bos_build/products/products_test.py` | registry now has three products |
| `packages/browseros/bos_build/core/context_test.py` | debug extension union includes Husk's |
| `packages/browseros/bos_build/cli/release_test.py` | `--all` spans three products |
| `packages/browseros/bos_build/core/products.py` | `extra_gn_args` field on ProductDescriptor (default empty) |
| `packages/browseros/bos_build/core/context.py` | appends `extra_gn_args` to product GN args |
| `packages/browseros/bos_build/core/planner.py` | inserts `husk_patches` after `patches` for product `husk` |
| `packages/browseros/bos_build/steps/__init__.py` | registers the `husk_patches` step |
| `packages/browseros/bos_build/config/copy_resources.yaml` | Husk icon entries; neo server entries also serve `husk` |
| `packages/browseros/bos_build/config/download_resources.yaml` | neo onboarding resources also serve `husk` |
| `packages/browseros/bos_build/config/BROWSEROS_RELEASE_MIN_CHROMIUM_VERSION` | lowered to 155.0.8059.26, the Chromium the public patches target (see note) |
| `packages/browseros/bos_build/core/step_test.py`, `steps/resources/resources_test.py` | expect the Husk step and product |
| `packages/browseros/bos_build/release/server_resources.py` | `--features husk` on the server cargo build for product `husk` |
| `packages/browseros/bos_build/products/resource_sources.py` | Husk source-resource entry |
| `packages/browseros/bos_build/release/extensions/specs.py` (+ `specs_test.py`, `release_test.py`) | Husk app extension recipe (`VITE_HUSK=1`, key env `HUSK_EXTENSION_KEY`) |
| `packages/browseros-agent/apps/claw-server/Cargo.toml`, `src/services/billing/config.rs`, `tests/billing_licence.rs` | `husk` feature: no billing gateway |
| `packages/browseros-agent/apps/claw-app/wxt.config.ts` | Husk name, key, update URL when `VITE_HUSK=1` |
| `packages/browseros-agent/apps/claw-app/modules/analytics/posthog-config.ts` | no PostHog key in Husk builds |
| `packages/browseros-agent/apps/claw-app/screens/settings/HelpSettings.tsx` | Husk help link |
| `packages/browseros-agent/apps/claw-server/src/config.rs` | `husk` feature: state in `~/.husk` / `~/.husk-dev` |
| `packages/browseros-agent/apps/claw-server/src/api/http/mod.rs`, `src/services/extension_updates.rs` | `husk` feature: trust Husk's extension ID |
| `packages/browseros-agent/apps/claw-server/tests/{billing_routes,cockpit_screencasts,canonical_routes,extension_updates}.rs` | extension ID per build |

Husk-only new files inside upstream folders (no merge conflicts, listed for completeness):
`apps/claw-app/lib/husk.ts`, `apps/claw-app/modules/analytics/posthog-config.husk.test.ts`,
`apps/claw-server/tests/husk_billing.rs`, `packages/browseros/bos_build/products/husk/*`.

Husk vs BrowserOS neo on one Mac: state `~/.husk` (neo `~/.browserclaw`), ports CDP 9120 / proxy 9020 /
HTTPS 9021 / server 9220 (neo 9110 / 9010 / 9011 / 9210), keychain "Husk Safe Storage", extension
`mpgccnbamihklmidnpgofjbaijlkmlgj`. Chromium patch 0003 sets the first two; the `husk` cargo feature matches them.

**Note on Chromium version:** upstream ships neo releases on Chromium 158 built from a patch
package that isn't in the public repo (`--patch-root`). The public patches target Chromium 155.
Husk builds 155 until it gets newer patches, which means it lags Chromium security fixes.

## Building Husk

- Server: `cargo build --features husk` (done by the build in source mode).
- App extension: `VITE_HUSK=1 bun run --filter @browseros/claw-app build`, signed with the PEM in
  `HUSK_EXTENSION_KEY` (Theo's key at `~/.husk/husk-extension-key.pem`; never commit it).
- Browser: `uv run browseros build --preset release --product husk --arch arm64 --resource-mode source`
  with signing and upload off until Plan 4.

## Build machine

Not provisioned yet (Plan 1, Task 2).
