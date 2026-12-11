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

## Build machine

Not provisioned yet (Plan 1, Task 2).
