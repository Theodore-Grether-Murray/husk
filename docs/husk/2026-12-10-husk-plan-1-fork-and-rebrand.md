# Husk Plan 1: Fork and Rebrand — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce a Husk.app debug build (arm64, unsigned) from a fork of BrowserOS. It carries Husk's own name, icon, bundle ID, data folder, extension identity and update endpoints, calls no BrowserOS server, runs beside an installed BrowserOS neo, and keeps neo's agent tools working.

**Architecture:**
- Husk is a new product descriptor (`id="husk"`) in BrowserOS's build system, with `gn_product="browserclaw"`. The GN layer (`buildflags.gni`) only accepts `browseros` or `browserclaw`, and patches switch on `browseros_product_browserclaw`, so Husk inherits every neo behavior and changes only identity.
- Husk's Chromium-source changes live as quilt patches in `series_patches/husk/`, applied after BrowserOS's own patches. BrowserOS's `chromium_patches/` files stay untouched, so monthly upstream merges conflict only in Husk's own files.

**Tech Stack:** BrowserOS build CLI (Python 3.12, `uv`, `bos_build`), Chromium 155.0.8059.26 (from `CHROMIUM_VERSION`), quilt series patches, Rust (claw-server, `cargo test`), WXT/React (claw-app, `bun`), macOS `sips`/`iconutil`/`strings`/`plutil`.

**Spec:** `relay/docs/superpowers/specs/2026-12-10-husk-browser-design.md` (phases 1–2). Roadmap: `relay/docs/superpowers/plans/2026-12-10-husk-roadmap.md`.

## Global Constraints

- License AGPL-3.0: keep `LICENSE` and BrowserOS/Chromium credits; Husk's fork repo is public on GitHub.
- Anti-goal: no BrowserOS name, logo, link, server or telemetry in what users see or what the app calls.
- Mac first: build and test `--arch arm64` only. Windows/Linux branding fields get sensible values but are not built.
- Keep merging upstream: Husk edits only these places, listed in `HUSK.md`:
  - its own dirs: `bos_build/products/husk/`, `chromium_files/products/husk/`, `resources/husk/`, `series_patches/husk/`, `tools/husk/`;
  - one-line registry edits;
  - claw-app/claw-server changes behind a `husk` switch.
- Product name: **Husk**. Bundle ID: `com.huskbrowser.Husk` (dev: `com.huskbrowser.dev.Husk`), **pending Theo's confirmation before Task 4**.
- Model key and Husk extension private key are secrets: never committed, never printed.
- Upstream base: the BrowserOS commit the fork starts from is recorded in `HUSK.md`.

## Review Focus

1. **BrowserOS neo is already installed on the same Mac.** Husk must use its own data folder, keychain group, extension ID and MCP address, and both must run at once without touching each other. → Task 7, Step 3.
2. **Update feeds don't exist yet** (Husk CDN comes in Plan 4). Sparkle and extension update checks hitting a missing URL must fail silently, without error dialogs, and the app must keep running. → Task 7, Step 4.
3. **No billing gateway in this build.** The trial, paywall and Pro screens must not lock any neo feature. → Task 6, Step 1 (Rust test), and Task 7, Step 5.
4. **Strings that only show up at runtime** (about page, keychain prompt, menu bar, DMG volume, the extension name in `chrome://extensions`) must say Husk, not BrowserOS. → covered by the `check_branding.sh` runtime-strings checks in Task 3, run in Task 7.
5. **The next BrowserOS release** must merge with conflicts only in Husk's own files. → Task 7, Step 6 (dry-run merge of upstream `main`).

---

### Task 1: Fork the repo, record the upstream base

**Files:**
- Create: `husk/HUSK.md`
- Create: `husk/docs/husk/2026-12-10-husk-browser-design.md` (copy of the spec)

**Interfaces:**
- Produces: repo at `~/Playing Around/husk` with remotes `origin` (Theo's GitHub `husk`) and `upstream` (`https://github.com/browseros-ai/BrowserOS`); `HUSK.md` with sections `Upstream base`, `Husk-owned paths`, `Upstream files edited` (each entry is path plus a one-line reason).

- [ ] **Step 1:** `git clone https://github.com/browseros-ai/BrowserOS "~/Playing Around/husk"`, then `git remote rename origin upstream`.
- [ ] **Step 2:** Write `HUSK.md`:
  - the upstream commit hash (`git rev-parse HEAD`) and the date;
  - the Husk-owned paths from Global Constraints;
  - an empty "Upstream files edited" table.
- [ ] **Step 3:** Copy the spec and roadmap into `docs/husk/`. Commit with the message `chore: start Husk fork of BrowserOS`.
- [ ] **Step 4: Ask Theo before publishing.** Create the public GitHub repo `husk` under his account, add it as `origin`, and push `main`. Expected: `git remote -v` shows both remotes.

### Task 2: Build Mac and baseline build

**Interfaces:**
- Produces: a cloud Mac with the BrowserOS toolchain, a Chromium checkout at `$CHROMIUM_ROOT` and a working `uv run browseros build`. Also a baseline unsigned neo debug app, used as Task 3's failing input.

- [ ] **Step 1: Theo rents the machine.** Requirements:
  - Apple Silicon with at least 32 GB RAM and a 500 GB SSD;
  - macOS and an Xcode/SDK at least the versions in `packages/browseros/bos_build/docs/nightly-macos-ci.md`.

  Install `uv`, Python 3.12, Rust (`rustup`), `bun` and depot_tools as listed in that doc.
- [ ] **Step 2:** From `packages/browseros`, run:

  ```bash
  uv sync && uv run browseros source ensure --root "$CHROMIUM_ROOT" --reset
  ```

  Expected: the checkout is at `CHROMIUM_VERSION`.
- [ ] **Step 3:** Run:

  ```bash
  uv run browseros build --preset debug --product browserclaw --arch arm64 --chromium-src "$CHROMIUM_ROOT/src"
  ```

  This takes hours the first time. Expected: an app named `BrowserOS neo Dev.app` in the out dir.
- [ ] **Step 4:** Launch it. Expected: the window opens, neo's cockpit new-tab loads, and its MCP endpoint responds to `initialize`. Use `relay`'s `src/neo.ts` with `NEO_MCP_URL` set to the URL shown on the app's MCP page.
- [ ] **Step 5:** Record the Xcode version, build time and out-dir path in `HUSK.md` under "Build machine".

### Task 3: Branding check script (the failing test for the whole plan)

**Files:**
- Create: `packages/browseros/tools/husk/check_branding.sh`
- Create: `packages/browseros/tools/husk/allowlist.txt`

**Interfaces:**
- Produces: `check_branding.sh <path/to/App.app>` prints every offending line and exits 1 on any hit, otherwise 0.

The script runs these checks:
1. `plutil -extract CFBundleIdentifier raw Contents/Info.plist` equals `com.huskbrowser.dev.Husk` (debug) and `CFBundleName` equals `Husk Dev`.
2. `strings -a` over every Mach-O file under `Contents/` plus `grep -r` over `Contents/Resources` and the bundled extension. Hits for `browseros.com` or `browserclaw` (case-insensitive) count, except lines matching `allowlist.txt`.
3. Hits for the user-visible names `BrowserOS neo` and `BrowserOS` in `.pak` and `.strings` locale files under `Contents/Frameworks/*/Resources/en.lproj` and `locale` paks.

`allowlist.txt` starts with these regexes:
- the AGPL/credits notice;
- `github.com/browseros-ai` in the about/credits page;
- internal identifiers the user never sees, such as the `browseros-claw-server` binary name (decided: kept in v1, only visible in Activity Monitor), the `chrome.browserOS` extension API name, and `browseros_` C++ symbols.

Every allowlist line carries a `# why` comment.

- [ ] **Step 1:** Write the script and allowlist.
- [ ] **Step 2:** Run it against the baseline neo build from Task 2. Expected: exit 1, with hits that include `cdn.browseros.com` and bundle ID `com.browseros.dev.BrowserClaw`. Save the hit list to `tools/husk/baseline-hits.txt` as the to-do list for Tasks 4–6.
- [ ] **Step 3:** Commit with the message `test: add Husk branding check`.

### Task 4: Husk product descriptor

**Files:**
- Create: `packages/browseros/bos_build/products/husk/__init__.py`, `.../husk/product.py`
- Modify: `packages/browseros/bos_build/products/__init__.py` (register `HUSK_PRODUCT`)
- Modify: `packages/browseros/bos_build/products/browserclaw/product.py`: add `"husk"` to `BROWSERCLAW_SERVER_BUNDLE.product_ids` (one line, listed in `HUSK.md`)
- Modify: `packages/browseros/bos_build/core/products.py`: add `HUSK_EXTENSION_ID = "<derived in Step 0>"` (one line)
- Test: `packages/browseros/bos_build/products/husk/product_test.py`

**Interfaces:**
- Consumes: `ProductDescriptor.define(...)` from `bos_build/core/products.py`.
- Produces: `HUSK_PRODUCT`, a `ProductDescriptor` with `id == "husk"`, buildable via `--product husk`; `HUSK_EXTENSION_ID`, a 32-character `[a-p]` ID derived from Husk's new extension public key.

- [ ] **Step 0: Generate the Husk extension keypair.** Run `openssl genrsa 2048`. Store the private key outside the repo, in Theo's password manager plus `HUSK_EXTENSION_PRIVATE_KEY_PATH` in the build Mac's `.env`. Derive the ID: SHA-256 of the DER public key, first 32 hex characters mapped 0–f → a–p. Put the ID into `core/products.py`.
- [ ] **Step 1: Write the failing golden test** `test_husk_descriptor` asserting:

  ```python
  p = PRODUCTS["husk"]
  assert p.gn_product == "browserclaw"
  assert p.display_name == "Husk" and p.dev_display_name == "Husk Dev"
  assert p.company_full_name == "Husk"
  assert p.mac.bundle_id == "com.huskbrowser.Husk"
  assert p.mac.dev_bundle_id == "com.huskbrowser.dev.Husk"
  assert p.mac.framework_name == "Husk Framework.framework"
  assert p.mac.dmg_volume_name == "Husk"
  assert p.artifact_prefix == "Husk" and p.release_prefix == "husk"
  assert p.homepage_url == "https://huskbrowser.com/"
  assert p.required_extension_ids == ((HUSK_EXTENSION_ID, "Husk app"),)
  assert p.server_bundle_ids == ("browserclaw-server",)
  assert "browseros" not in (p.homepage_url + p.support_url + p.bugtracker_url).lower()
  ```

- [ ] **Step 2:** Run `uv run python -m pytest bos_build/products/husk/product_test.py -v`. Expected: FAIL (`KeyError: 'husk'`).
- [ ] **Step 3: Define `HUSK_PRODUCT`** with `ProductDescriptor.define(...)` and these values:
  - `id="husk"`, `display_name="Husk"`, `company="Husk"`, `mac_bundle_domain="com.huskbrowser"`;
  - `summary="The browser that does the task for you"`;
  - `description="Husk is a Chromium-based browser with a built-in AI agent."`;
  - `homepage_url="https://huskbrowser.com/"`, `support_url="https://huskbrowser.com/help"`;
  - `bugtracker_url="https://github.com/<theo>/husk/issues"`;
  - a newly generated `windows_installer_guid` (`uuidgen`);
  - `required_extensions=((HUSK_EXTENSION_ID, "Husk app"),)`, which drops the BrowserOS bug reporter;
  - overrides `gn_product="browserclaw"` and `server_bundle_ids=("browserclaw-server",)`.

  Register it in `PRODUCTS`.
- [ ] **Step 4:** Run the test plus the existing `bos_build/products/products_test.py`. Expected: all PASS. The upstream golden tests are unchanged.
- [ ] **Step 5:** Run `uv run browseros product doctor`. Expected: it reports only overlay and resource files missing for `husk`. Those are Task 5's input.
- [ ] **Step 6:** Commit with the message `feat: add Husk product descriptor`.

### Task 5: Husk identity files: branding overlay, icons, extension key, data folder

**Files:**
- Create: `packages/browseros/chromium_files/products/husk/` (every file `browserclaw/` has: `chrome/app/theme/chromium/BRANDING.debug`, `BRANDING.release`, `chrome/enterprise_companion/branding.gni`, `chrome/updater/branding.gni`)
- Create: `packages/browseros/resources/husk/icons/**` and `resources/husk/dmg-assets/**`. These have the same file names and sizes as `resources/browserclaw/`.
- Create: `packages/browseros/tools/husk/make_icons.sh`
- Create: `packages/browseros/series_patches/husk/0001-husk-product-dir-and-extension-id.patch`
- Modify: `packages/browseros/series_patches/series.macos` (append the Husk patch lines at the end)

**Interfaces:**
- Consumes: `HUSK_PRODUCT` (Task 4).
- Produces:
  - a GN arg `browseros_product_dir_name_override` (string, default `""`).

- [ ] **Step 1:** Confirm `HUSK_EXTENSION_ID` from Task 4 Step 0 is in `core/products.py`; the CRX gets packed with that private key.
- [ ] **Step 2:** Write the `BRANDING.*` files:
  - `COMPANY_FULLNAME=Husk`, `PRODUCT_FULLNAME=Husk`;
  - `COPYRIGHT=Copyright @LASTCHANGE_YEAR@ Husk. All rights reserved.`;
  - `MAC_BUNDLE_ID=com.huskbrowser.Husk`;
  - `MAC_TEAM_ID=` set to Theo's Team ID, or `0000000000` until he enrolls (debug builds are unsigned).
- [ ] **Step 3:** Write `make_icons.sh <logo_1024.png>`. It regenerates every PNG/ICNS/XPM in `resources/husk/icons` at the dimensions of the matching `resources/browserclaw/icons` file, using `sips` for PNG, `iconutil` for `.icns`, and `actool` for `Assets.car`. Input: a 1024×1024 Husk logo PNG. Until Theo supplies one, use a placeholder: a "H" glyph on chrome-yellow `#F5C518`, rounded square.
- [ ] **Step 4:** Write the series patch. It changes two upstream files:
  - **`chrome/browser/browseros/buildflags.gni`:** add `declare_args(){ browseros_product_dir_name_override = "" }`, and use it for `browseros_product_dir_name` when non-empty.
  - **`chrome/browser/browseros/bundled_extensions/BUILD.gn` and `bundled_extensions.json`:** when `browseros_product_dir_name_override == "Husk"`, bundle `<HUSK_EXTENSION_ID>.crx` instead of `pjimfkbpehlcllblajnpfamdfjhhlgkc.crx`.
  - **The extension-ID constant:** make the constant `browseros_constants.h` uses for the claw extension ID come from a GN-generated define, so Husk's ID replaces it.

  Pass `--gn-arg 'browseros_product_dir_name_override="Husk"'` through Husk's product GN args: add a `extra_gn_args` override field in `HUSK_PRODUCT` if `define()` lacks one, extending `get_product_gn_args` by one line (listed in `HUSK.md`).
- [ ] **Step 5:** Run `uv run browseros product doctor`. Expected: green for `husk`.
- [ ] **Step 6:** Run `uv run browseros build --preset debug --product husk --arch arm64 --show-plan`. Expected: the plan lists `series_patches` including `husk/0001-…`, and the GN args include `browseros_product = "browserclaw"` and the override.
- [ ] **Step 7:** Commit with the message `feat: Husk branding, icons, extension identity, data folder`.

### Task 6: Husk endpoints, billing off, telemetry off, claw-app rebrand

**Files:**
- Create: `packages/browseros/series_patches/husk/0002-husk-endpoints.patch`. It rewrites the URLs in:
  - `chrome/browser/browseros/core/browseros_constants.h` (extensions JSON and update manifest);
  - `chrome/browser/mac/sparkle_glue.mm` (appcast);
  - `chrome/browser/browseros/server/browseros_server_config.cc` (claw-server appcasts);
  - `chrome/browser/resources/settings/about_page/about_page.ts` (links).

  Each one is guarded by the Husk GN flag from Task 5.
- Modify: `packages/browseros-agent/apps/claw-server/Cargo.toml`: add feature `husk`.
- Modify: `packages/browseros-agent/apps/claw-server/src/services/billing/config.rs`: with `feature = "husk"`, the gateway is `None`.
- Modify: `packages/browseros-agent/apps/claw-app/wxt.config.ts`: when `HUSK=1`, use `name: 'Husk'`, `description: 'Husk — the browser that does the task for you.'`, Husk's public key as `key`, and the Husk `update_url`.
- Modify: `packages/browseros-agent/apps/claw-app/modules/analytics/Analytics.tsx` and `capture.hooks.ts`: no-op when `import.meta.env.HUSK`.
- Modify: `packages/browseros-agent/apps/claw-app/screens/settings/HelpSettings.tsx`: Husk help and bug links when `HUSK`.
- Modify: `packages/browseros-agent/packages/shared/src/constants/urls.ts`: `CDN` and `KLAVIS_PROXY` come from `HUSK` env. Klavis is `''` (disabled) for Husk.
- Test: `packages/browseros-agent/apps/claw-server/tests/husk_billing.rs`
- Test: `packages/browseros-agent/apps/claw-app/modules/analytics/Analytics.husk.test.tsx`

**Interfaces:**
- Produces: one Husk endpoint set used everywhere. `HUSK_CDN = "https://cdn.huskbrowser.com"`, with these feeds:
  - appcast: `${HUSK_CDN}/appcast`
  - claw-server appcast: `${HUSK_CDN}/appcast-server.xml`
  - extension update manifest: `${HUSK_CDN}/extensions/update-manifest.xml`
  - extensions JSON: `${HUSK_CDN}/extensions/extensions.json`

  The alpha variants add `.alpha` like upstream. Plan 4 hosts these files.
- Produces: the build commands `cargo build --features husk` and `HUSK=1 bun run build` for claw-app. Husk's product build must pass both. Find where `ServerBundle` source build and the extension build are invoked (`bos_build/release/extensions/build.py`, `server_binaries.py`) and thread the product id through, as one-line, `HUSK.md`-listed edits.

- [ ] **Step 1: Write the failing Rust test** `husk_build_has_no_billing_gateway`: with `--features husk`, `BillingConfig::for_build().gateway` is `None`. Also, a session API call that requires Pro on a gated feature returns the same result as an open-source build with no billing. Mirror the setup in `tests/billing_routes.rs`.
- [ ] **Step 2:** Run `cargo test -p claw-server --features husk husk_build_has_no_billing_gateway`. Expected: FAIL.
- [ ] **Step 3:** Implement the `husk` feature in `config.rs`. Run the test: PASS. Run `cargo test -p claw-server` without the feature: still PASS (upstream behavior unchanged).
- [ ] **Step 4: Write the failing vitest** `does not send analytics in Husk builds`. With `import.meta.env.HUSK = '1'`, rendering `<Analytics>` and calling the capture hook makes zero network calls; spy on the PostHog client's init and capture.
- [ ] **Step 5:** Implement the analytics no-op and the other claw-app/shared edits. Run `bun test` in `apps/claw-app`. Expected: the new test passes, existing tests pass.
- [ ] **Step 6:** Write `0002-husk-endpoints.patch` and append it to `series.macos`. Confirm `uv run browseros build ... --show-plan` lists it.
- [ ] **Step 7:** Commit with the message `feat: Husk endpoints; billing and telemetry off`.

### Task 7: Full Husk build and acceptance

**Interfaces:**
- Consumes: everything above.
- Produces: `Husk Dev.app`, a passing `check_branding.sh`, and the results recorded in `HUSK.md` under "Plan 1 acceptance".

- [ ] **Step 1:** Run:

  ```bash
  uv run browseros build --preset debug --product husk --arch arm64 --chromium-src "$CHROMIUM_ROOT/src"
  ```

  Expected: `Husk Dev.app` in the out dir.
- [ ] **Step 2:** Run `tools/husk/check_branding.sh "out/.../Husk Dev.app"`. Expected: exit 0. Fix any hit at its source (Tasks 4–6), not by allowlisting user-visible text.
- [ ] **Step 3: Coexistence.** Install the current public BrowserOS neo on the build Mac, run both, and check:
  - Husk's profile is at `~/Library/Application Support/Husk*`, and neo's folder modification time didn't change;
  - the keychain item names differ;
  - both MCP endpoints answer `initialize`, at different ports/URLs, as shown on each app's MCP page;
  - in `relay/`, run `NEO_MCP_URL=<husk url> bun src/server.ts` and run the Wikipedia task from the MVP ("Who makes Kimi K3 and when was it released?"). Expected: done, with a correct answer and steps in Husk's tab group.
- [ ] **Step 4: Missing feeds.** With `cdn.huskbrowser.com` unresolvable, launch Husk, wait 5 minutes and open About. Expected: no error dialog, the app keeps working, and the About page shows "Husk" and an update-check failure at most.
- [ ] **Step 5: No paywall.** In the cockpit, start a session, open replay, and open the Pro, trial and settings screens. Expected: nothing is locked, and no BrowserOS checkout link appears.
- [ ] **Step 6: Upstream merge dry run.** Run `git fetch upstream && git merge --no-commit --no-ff upstream/main`. Expected: conflicts only in files listed in `HUSK.md`. Then run `git merge --abort` and record the result.
- [ ] **Step 7:** Commit `HUSK.md` with the message `docs: Plan 1 acceptance results`. Ask Theo before pushing.
