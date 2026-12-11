# Husk Browser (formerly Relay): design

Date: 2026-12-10 · Owner: Theo · Status: draft for approval

## Intent

Husk turns into a real product: **its own Chromium-based browser** that anyone can download,
with an AI agent built in that does tasks in real tabs while you watch. The user never sets up
a model or pastes a key. They sign in, start a trial and subscribe, and **Husk pays for the AI**.

The agent runs on a cheap open model (Kimi K3 today) so a subscription can be profitable. In
today's test, Kimi K3 found the cheapest nonstop SFO→JFK on Google Flights in about 20 steps and
3 minutes, and the answer matched the live page.

Today's state: a working local MVP called Relay (`relay/`, Bun server + web UI) drives an installed
BrowserOS neo over its MCP endpoint. The look and features come from `relay-prototype/index.html`.

## Goals (v1)

1. A Mac app called **Husk** (its own name, icon, bundle ID and data folder) built from a fork of
   BrowserOS, which is itself a Chromium fork. It installs and runs next to Chrome and BrowserOS
   without touching either.
2. The agent is built in. It opens on first launch, works out of the box, and needs no external
   agent, MCP setup or API key.
3. The prototype's features, inside the browser:
   - **Sessions:** chat a task, watch the agent work in its own tab group, steer it mid-run.
   - **Take over / Pause / Hand back / Stop**, plus agent-initiated "I need your help" for
     logins, codes and captchas.
   - **History** with step-by-step **Replay**.
   - **Workflows**: make one from a run, run it now, schedule it (daily, weekdays, weekly,
     every 30 min), and mark watchers whose result changed. Notifications report results.
4. **Accounts and a subscription.** Sign in, a free trial, a monthly plan, and a usage cap
   that protects margin. Husk's own cloud holds the model key and charges users.
5. **Shipping.** A signed, notarized DMG; auto-updates; a download page.
6. **Onboarding (Theo's call): the one-click "bring all your sign-ins" flow** from
   `relay-prototype/index.html`, built on BrowserOS's Chrome import. It goes:
   1. "Hi, I'm Husk" intro.
   2. "Want your agent signed in like you?" with chips that are on by default: Signed-in sites,
      Passwords, Bookmarks, History, Autofill (Extensions and Search engines off), and a
      source-profile picker (Chrome, Safari, Arc).
   3. The macOS keychain prompt, where the user clicks **Allow**.
   4. Import progress: "You're signed in to N sites".
   5. "You're set. Try one."

   The user only has to click OK through it. Husk account sign-in and the trial or checkout slot
   in after the import. The "Which AI should drive?" and texting steps are gone.

## Non-goals (v1)

- Windows and Linux builds. The build system supports them; they come after Mac proves out.
- Connecting outside agents (Claude Code, Codex, Cursor) to Husk. neo's harness supports this;
  Husk hides it in v1 to stay a single, simple product. It can come back later as a "connect
  your own agent" setting.
- Texting or iMessage tasks, a mobile app, team plans, a marketplace of shared workflows.
- Bring-your-own-key as the main path. It can be a hidden setting for Theo's own testing.

## Anti-goals (a failure even if it works)

- Any BrowserOS name, logo, link, server or telemetry left in what users see or what the app
  calls. A user should never be sent to browseros.com.
- An unprofitable subscription: unlimited heavy use on a flat fee with no cap.
- The agent typing passwords or card numbers, or completing purchases or sends on its own.
  It stops before the final confirm, as it does today.
- A broken update path that leaves users stuck on an old Chromium with known security holes.

## Constraints

- **License: AGPL-3.0.** The fork inherits it. Husk's browser and in-browser code must be
  published (a public GitHub repo), with the license and credit to BrowserOS and Chromium kept.
  The cloud service (billing, model proxy) is separate software. It talks to the browser over
  HTTP and can stay private.
- **Trademark.** Remove BrowserOS and neo branding, and keep "Husk" distinct from BrowserOS
  marks.
- **Build machine.** A Chromium build needs about 100 GB of disk, many cores and lots of RAM,
  plus a recent Xcode for Chromium 155. Theo's Mac has 114 GB free, 8 cores, 16 GB RAM and
  Xcode 15.3, which is not enough. Builds run on a rented cloud Mac (for example an
  M2 Pro / 32 GB+ / 300 GB+ dedicated host). Incremental builds after the first are much faster.
- **Apple.** An Apple Developer account ($99/yr) is needed for Developer ID signing and
  notarization, or Gatekeeper blocks the app.
- **Upstream (Theo's call): keep merging BrowserOS.** Husk pulls in BrowserOS releases on its
  own schedule. Nothing happens automatically: someone merges, builds, tests and ships. Aim for
  about monthly, and sooner for Chromium security fixes, since users are signed in to email and
  banking. Husk's changes stay small and isolated (a product config, a handful of config
  points, feature switches) so merges stay cheap.
- **Chromium security updates.** Upstream ships roughly every 4 weeks. Husk has to rebase on
  BrowserOS's Chromium bumps, or do its own, and ship updates promptly.
- **Model costs.** Husk pays Moonshot per token. A long task (for example ~20 steps) costs real
  money, so pricing and caps come from measured cost per task (see Open numbers).

## Approaches considered

| Approach | Trade-off | Decision |
|---|---|---|
| **Fork BrowserOS** (rebrand, add Husk's agent and screens) | Weeks, not months. Inherits tab groups for agents, Chrome import, takeover, replays, recordings, signing, Sparkle updates, and license and trial plumbing. Must publish code (AGPL) and follow BrowserOS's Chromium rebases. | **Chosen by Theo** |
| Fork plain Chromium or ungoogled-chromium | Can stay closed-source, but rebuilding agent tab groups, the MCP and CDP tools, takeover, replay and import is months of work. | Rejected: too slow |
| Desktop shell (Electron) with embedded Chromium | Fast to build, but it isn't a Chromium fork: no real browser chrome, worse extension and import story. | Rejected: Theo wants a real browser |

Who pays for the AI: **Husk pays, users subscribe** (Theo's call). Bring-your-own-key was the
alternative; it stays only as a hidden dev setting.

## Design

### What's in the BrowserOS repo today (what the fork starts from)

- `packages/browseros/`: the Chromium fork build system (`browseros setup/apply/build/package/
  sign`), 426 patch files on Chromium 155.0.8059.26, branding resources, and per-product file sets
  under `chromium_files/products/{browseros,browserclaw}`.
- `packages/browseros-agent/apps/claw-server/` (Rust): the bundled local server, with sessions,
  recordings, replay, screenshots, the agent harness (connects external agents), billing and
  licence checks (ed25519-signed licences from a gateway), first-run and extension updates.
- `packages/browseros-agent/apps/claw-app/` (WXT extension, React + shadcn): cockpit,
  task-detail, replay, skills, pro (trial and price panel), and settings screens.
- `crates/neo-sdk/*`: the browser-driving engine (MCP tools: snapshot, act, tabs, human help…).
- Cloud endpoints the code uses, all of which Husk must replace or remove:
  - `cdn.browseros.com`: extension and server updates, Sparkle appcasts, releases.
  - `neo-billing(-staging).browseros.com`: the licence and billing gateway. Its source is **not**
    in the repo; only the client side is.
  - `llm.browseros.com`: config and a proxy.
  - `docs.browseros.com` and `browseros.com`: links.
  - Telemetry and analytics keys.

### Architecture

```
Husk.app (fork of BrowserOS)
 ├─ Chromium + BrowserOS patches + Husk branding product ("products/husk")
 ├─ Husk UI (built-in extension pages, adapted from claw-app)
 │    New tab = "What should I go do?" · Session thread with live card · History + Replay ·
 │    Workflows · Settings/Account · Onboarding
 ├─ claw-server (bundled local server, Rust): sessions, recordings, screenshots, replay,
 │    licence checks, scheduler, browser tools (neo engine)
 └─ Husk agent loop (built-in harness): model picks tools → neo engine acts in the agent's
      own tab group → screenshot per page-changing step → steps streamed to the UI
                │  HTTPS, with the user's signed licence / session token
                ▼
Husk Cloud (private)
 ├─ Accounts (email sign-in)                ├─ Model proxy: holds the Moonshot key, forwards
 ├─ Billing (Stripe Checkout + portal,      │  OpenAI-format chat calls to Kimi K3, counts
 │  webhooks → plan status)                 │  tokens per user, enforces caps and rate limits
 ├─ Licence signer (ed25519, same format    └─ Update feeds: Sparkle appcast + extension/server
 │  claw-server already verifies)              update manifests on Husk's own CDN
```

### Key decisions

1. **The agent loop.** Port today's proven loop from `relay/src/agent.ts` into the fork as a
   built-in harness, so it runs inside the app with no external agent.
   - The behavior carries over: allowed tools, a `step` label on every tool call, screenshots
     after page-changing tools, the takeover/pause/steer queue, trimming old snapshots, and the
     safety rules in the system prompt.
   - Model calls go to **Husk Cloud's proxy** instead of Moonshot directly. The app never holds
     the model key.
   - *Builder's call:* write it in Rust inside claw-server, next to the existing harness and
     session services, or ship it as a bundled sidecar process that claw-server starts.
     Recommended: claw-server, so sessions, recordings and replay use the existing storage.
2. **The UI.** Husk's screens are built in `claw-app` (React), with the prototype's look:
   Inter/Inter Tight, chrome-yellow agent color, the live card, replay player and workflow
   dialog. Existing claw-app screens (cockpit, replay, task-detail, skills, pro) are reused or
   reskinned, not rewritten, where they fit. Workflows map onto neo's skills where possible.
3. **Branding.** Add a `husk` product in the build system (`chromium_files/products/husk`, a
   product config): app name, bundle ID (e.g. `com.husk.browser`), icons, user-data dir,
   keychain group, about page and default new tab. Strip BrowserOS strings and links from the
   UI.
4. **Cloud swap.** Change every `*.browseros.com` constant to Husk endpoints, behind one config:
   - `urls.ts` in the shared package, the billing `config.rs` gateway URL and public keys
     (Husk's own ed25519 keypair), Sparkle feed URLs, and the extension-update manifest URL.
   - Telemetry: off by default or pointed at Husk's own PostHog project. Its privacy line must
     say what is collected.
5. **Husk Cloud** is a new, separate service (private repo):
   - **Auth:** email magic link, plus Google sign-in.
   - **Billing:** Stripe Checkout and the customer portal. Webhooks set the plan status. On a
     change, the signer issues a fresh licence that claw-server verifies offline-tolerantly.
   - **Model proxy:** an OpenAI-compatible `/v1/chat/completions` that checks the licence,
     forwards to **Kimi K3 on a US-based host** (Theo's call; Together AI lists `kimi-k3`, and
     Fireworks or OpenRouter's US-only providers are alternatives, so the builder picks one after
     comparing price, speed and tool-calling reliability). Users' page content must not go to
     Moonshot's China-hosted API; that API is for Theo's own dev testing only. The proxy records prompt and completion tokens per user, and returns
     a clear "you've hit this month's limit" error that the app shows with an upgrade path.
   - **Hosting** (builder's call): any small always-on host (Fly.io, Railway or Vercel
     functions + Postgres).
6. **Plans** (*Claude's proposal; Theo to confirm the numbers*):
   - A 7-day free trial with a task cap. **No card to start it** (Theo's call): sign-in alone
     starts the trial. A card is asked for only at the end, to continue on Pro.
   - Because Husk pays for every trial task, the cloud enforces abuse controls:
     - The trial needs a verified email (magic link) or Google sign-in.
     - Disposable-email domains are blocked.
     - One trial per account **and** per Mac (device ID from the install).
     - A tight trial cap (a small number of tasks, sized from measured cost per task).
     - Per-account rate limits.
     - When a cap is hit, the app shows "trial used up: subscribe to keep going".
   - Pro at about $20/month with a monthly usage allowance, measured in tokens and shown to
     users as "tasks".
   - The cap is set after measuring real cost per task (see Open numbers).
7. **Safety.** Keep today's rules:
   - No credentials or payment-card tools exposed to the model.
   - Stop before purchases and sends.
   - Page content is treated as untrusted.
   - Human help for logins, codes and captchas.
8. **Release pipeline.** On the cloud Mac, `browseros setup → apply → build → package →
   sign/notarize` produces `Husk.dmg`. The DMG and Sparkle appcast go to Husk's CDN (for
   example Cloudflare R2), and the download link goes on a simple site.

### Phases (order matters; each ends in something usable)

1. **Build it.** Fork the repo, rent the build Mac, and build unmodified BrowserOS once to prove
   the toolchain. This is the longest single wait.
2. **Make it Husk.** Add the branding product and swap the cloud constants, with telemetry off.
   It builds and runs as "Husk" with Husk's data folder.
3. **Agent inside.** Port the agent loop and Husk screens. Point it at the model proxy, or at a
   dev key until the proxy exists.
4. **Husk Cloud.** Accounts, Stripe, licence signer and model proxy. Wire up the app's
   sign-in, trial and paywall screens.
5. **Ship.** Sign, notarize and auto-update; download page; Theo plus a few testers on real
   installs.

### Calls made after the builder review (Claude's calls; Theo can override)

- **Accounts, not bare licence keys.** Users sign in (email magic link or Google). Husk Cloud
  issues a licence in the format claw-server already verifies, bound to the account and the
  install. Allowances and caps count **per account**, with up to 3 Macs per account. The
  BrowserOS billing client (`billing/client.rs`, `licence.rs`) is adapted rather than copied
  wholesale, because its install-and-pasted-key model and undocumented gateway API don't fit
  accounts.
- **Workflow runs use the allowance** (confirmed by Theo). Scheduled runs and watchers count against the user's
  monthly allowance like any other run.
  - Watchers can't run more often than every 30 minutes, and run only on paid plans.
  - The workflow dialog shows the estimated monthly use before saving.
  - In v1, schedules run only while Husk is open: no background launch agent or login item.
    A login-item option can come later.
- **v1 ships with these neo/claw-server features off and hidden:**
  - pursue/"ultrafast" (it calls BrowserOS's own model)
  - captcha solving
  - Claude Desktop and outside-agent connections
  - hosted APIs
  - BrowserOS feedback and error reporting
  
  Each is turned off with a build flag or config switch rather than deleted, to keep upstream
  merges simple. Error reporting may point at Husk's own endpoint.

- **How Husk behaves on sites (Theo: "do what BrowserOS already does").**
  - **Runs locally.** It uses the user's own browser, logins and IP; only model calls leave the
    Mac.
  - **Keeps BrowserOS's `navigator.webdriver` patch** (always reports false). Husk is a browser
    people also use by hand, and without the patch every user's own browsing would be flagged
    as automated.
  - **Leaves BrowserOS's `neo-captcha` auto-solver off** (it pays CapSolver/2Captcha to solve
    reCAPTCHA, Turnstile, Arkose and similar). Captchas, security checks and logins go to the
    user through human help.
  - **Adds nothing on top to disguise the agent from site bot detection.** No fingerprint
    spoofing, no fake mouse movement.
  - **Paces itself like a person.** Human-speed actions, per-site action limits, and a pause
    with a hand-off to the user when a site pushes back.
  - **No social-media-specific automation in v1.** No bulk like, comment, follow or DM features.
    Creators use the general agent; the first audience is content creators.
- **Privacy.** Page content goes to the US model host only to decide the next step. The privacy
  policy and onboarding say so plainly. An on-device small-model mode is a possible later add-on,
  not v1: Kimi K3 is far too large to run on a Mac.

## Must be decided before phase 2 (branding)

Theo hasn't settled these yet. Phase 1 (building unmodified BrowserOS) doesn't need them.
- **Name: Husk (decided by Theo, 2026-12-10).** Chosen over "Relay", which is crowded in this space (Relay.app, plus several "Relay" agent-browser extensions), with no free domain. On 2026-12-10 `huskbrowser.com` was available ($12.08/yr at Namecheap) and will be bought later; `usehusk.com`, `tryhusk.com`, `gethusk.com` and `husk.com` were taken. A small AI tool also called "Husk" exists, so run a trademark check before launch.
- **The domain** for the site, downloads, the account server and the update feeds.
- **Who owns the Apple Developer account:** Theo personally or a company. This sets the name
  shown on the signed app.
- **The bundle ID.** It follows from the name and domain, and is permanent once users install.

## Open numbers and questions for the builder

- Measured Kimi K3 cost per typical task, which sets the trial and Pro caps.
- Whether BrowserOS's onboarding (Chrome import) works unchanged under a new bundle ID and
  keychain group.
- How far BrowserOS's patches assume its own product name or IDs (found during phase 2).

## Left to the builder

The Rust-vs-sidecar placement of the agent loop, Husk Cloud's stack and host, the CDN choice,
how existing claw-app screens are reskinned versus replaced, and test strategy. Keep each phase
shippable.
