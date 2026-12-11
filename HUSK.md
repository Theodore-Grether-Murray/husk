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

**Note on Chromium version:** upstream ships neo releases on Chromium 158 built from a patch
package that isn't in the public repo (`--patch-root`). The public patches target Chromium 155.
Husk builds 155 until it gets newer patches, which means it lags Chromium security fixes.

## Build machine

Not provisioned yet (Plan 1, Task 2).
