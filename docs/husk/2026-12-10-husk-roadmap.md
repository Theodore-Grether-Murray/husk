# Husk Browser: roadmap

**Spec:** `relay/docs/superpowers/specs/2026-12-10-husk-browser-design.md`

The design covers four systems that can each be built and tested on their own. Each gets its own
plan, written just before it starts so it can use what the previous plan learned.

| # | Plan | Delivers | Depends on | Status |
|---|---|---|---|---|
| 1 | **Fork and rebrand** (`2026-12-10-husk-plan-1-fork-and-rebrand.md`) | A Husk.app debug build on a cloud Mac. It has Husk's name, icon, bundle ID, data folder, extension ID and ports, and no BrowserOS endpoints. It runs beside BrowserOS neo, and neo's agent tools work. | Theo rents the build Mac | Written |
| 2 | **Agent inside** | The Relay agent loop (`relay/src/agent.ts`) ported into claw-server as a built-in harness. Husk's screens (session thread and live card, take over, history and replay, workflows and schedules, one-click import onboarding) built in claw-app. Model calls go to a configurable OpenAI-compatible URL. Hides the v1-off features: ultrafast/pursue, captcha solving, outside-agent connections, BrowserOS feedback. | Plan 1 | Not written |
| 3 | **Husk Cloud** | Accounts (magic link and Google), Stripe (no-card trial, Pro), abuse controls, an ed25519 licence signer in the claw-server format, and a US Kimi K3 proxy with metering and caps. The app's sign-in and paywall are wired to it. | Can start alongside Plan 2; wiring needs Plan 2 | Not written |
| 4 | **Ship** | Developer ID signing and notarization, Husk CDN (R2) with Sparkle appcasts and an extension feed, a release build, a download page, and the monthly BrowserOS-merge routine. | Plans 1–3; Apple Developer account | Not written |

**Before Plan 1, Task 4:** Theo confirms the bundle ID domain. The proposal is `com.huskbrowser`,
which follows huskbrowser.com. A bundle ID can't change once users install. Domain purchase and
Apple enrollment can wait until Plan 4.
