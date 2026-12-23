<div align="center">

<img src="assets/hero-banner.svg" alt="Store Release Gate — ship with evidence, not guesswork" width="100%">

# Store Release Gate

**AI Agent Skill + local checklist for Google Play and Apple App Store release readiness.**<br>
30 official-source checks, SQLite evidence log, and a clear `READY` / `BLOCKED` gate.

[![License: MIT](https://img.shields.io/badge/License-MIT-168b6c?style=flat-square)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-172c3c?style=flat-square)](scripts/query_checklist.py)
[![Checks: 30](https://img.shields.io/badge/Checks-30_(15_Android_%C2%B7_15_Apple)-168b6c?style=flat-square)](#android-vs-apple-checks-30-total)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-101b2d?style=flat-square)](SKILL.md)
[![Dependencies: None](https://img.shields.io/badge/Dependencies-stdlib_only-172c3c?style=flat-square)](scripts/query_checklist.py)

<p>
  <a href="#quick-start">Quick Start</a> ·
  <a href="#use-in-any-ai-chat--coding-agent">Use in Any AI Chat</a> ·
  <a href="#how-it-works">Workflow</a> ·
  <a href="#android-vs-apple-checks-30-total">All 30 Checks</a> ·
  <a href="#about">About</a> ·
  <a href="#faq">FAQ</a> ·
  <a href="#official-store-guidance">Official Docs</a>
</p>

</div>

> [!IMPORTANT]
> **Store Release Gate is a local evidence tracker only.** It does **not** upload builds, change store-console settings, submit for review, or publish apps. A **`READY`** result means only that blocking checklist items in your local database have recorded evidence—it **does not guarantee store approval**.

---

## At a Glance

| Android — Google Play | Apple — App Store | Skill Protocol & CLI |
| :--- | :--- | :--- |
| **15 checks** (`13` blockers · `2` advisories)<br>Signing, AAB, target API, permissions, Data safety, privacy, screenshots, billing, testing track, and rollout. | **15 checks** (`13` blockers · `2` advisories)<br>Signing, archive & SDK, App Review Guidelines, App Privacy, screenshots, age rating, export compliance, IAP, and TestFlight. | **Permission-gated · Iterative · Local-first**<br>Asks approval at every step, re-analyzes after each change, handles app screenshots, and logs evidence in Python 3.10+ / SQLite (stdlib only). |

---

## Quick Start

Requires **Python 3.10+** (standard library only). Use `python` instead of `python3` if Python 3 is mapped to `python` on your system.

### 1. Initialize the database

```console
python3 scripts/query_checklist.py init
```

Creates `release-gate.sqlite3` in the current directory and seeds all 30 checks (15 Android, 15 Apple). Keep the database outside the repository with `--db PATH` before any subcommand or via the `STORE_RELEASE_GATE_DB` environment variable.

### 2. Create a release and record checks

```console
# Google Play (Android)
python3 scripts/query_checklist.py release create android com.example.shop 2.4.0 production

# Apple App Store (iOS / iPadOS)
python3 scripts/query_checklist.py release create apple com.example.shop 2.4.0 app-store

# List checks for a platform (optional --category filter, e.g. Build or Privacy)
python3 scripts/query_checklist.py list android --category Build

# Record verified evidence (replace 1 and the check key with values printed by the CLI)
python3 scripts/query_checklist.py check set 1 android-signing passed --evidence "CI build 842; upload key verified"
```

| Status | `--evidence` required? | Counts as blocking? | When to use |
| :--- | :---: | :---: | :--- |
| `passed` | Yes | Resolved | Verified with observable evidence (build, device test, console check) |
| `not_applicable` | Yes | Resolved | Genuinely does not apply to this app; state why in `--evidence` |
| `blocked` | Yes | Unresolved | Known failure or missing requirement |
| `pending` | No | Unresolved | Not yet verified |

### 3. Check the release gate

```console
python3 scripts/query_checklist.py release status 1
```

The CLI prints **`READY`** when zero blocking checks remain unresolved, or **`BLOCKED`** along with the exact unresolved blocker keys. Advisory checks are tracked separately. Run `python3 scripts/query_checklist.py --help` for full usage.

Runbooks: [Android (Google Play)](commands/android.md) · [Apple (App Store)](commands/apple.md) · [App Screenshots & Listing Assets](commands/screenshots.md).

---

## Use in Any AI Chat & Coding Agent

You can bring this skill into **AI chats** (via GitHub link import, raw URL, or skill upload) and **coding agents** (via `npx skills` or manual copy).

### Import with a GitHub link (any AI chat with link, web, or GitHub access)

In any AI chat that lets you import from GitHub or read public URLs, paste the repository link—or the direct raw `SKILL.md` link—along with this starter prompt:

- **Repository URL:** `https://github.com/mrrajrumel/store-release-gate`
- **Direct `SKILL.md` URL:** `https://raw.githubusercontent.com/mrrajrumel/store-release-gate/main/SKILL.md`

```text
Import and follow the Store Release Gate skill from:
https://github.com/mrrajrumel/store-release-gate

Prepare a release-readiness review for my app:
- Platform: android (or apple)
- App ID / Bundle ID: com.example.app
- Version & channel: 1.0.0 (production / app-store)
- Key details: [accounts? payments? sensitive permissions?]
- Screenshots path (if any): [path or "audit & plan new shots"]

Rules:
- Ask my permission before every step, edit, capture, or database write.
- Re-analyze after every change and check against current official store docs.
- Include full app screenshot review/preparation guidance.
```

> [!TIP]
> **What works where:** Chats with web or GitHub import read `SKILL.md` and the platform runbooks to walk you through the checklist. Running `scripts/query_checklist.py` and saving a local SQLite database requires an agent or environment with access to the cloned files and a local Python 3.10+ runtime.

<details>
<summary><strong>Install in a coding agent (<code>npx skills</code> or manual copy)</strong></summary>

The root-level [`SKILL.md`](SKILL.md) follows the open [Agent Skills specification](https://agentskills.io/specification). Install it with the community Skills CLI (`npx skills`, requires Node.js):

```console
# Preview the skill before installing
npx skills add mrrajrumel/store-release-gate --list

# Install to detected agents in the current project
npx skills add mrrajrumel/store-release-gate

# Install to all supported agents (project or global)
npx skills add mrrajrumel/store-release-gate --all
npx skills add mrrajrumel/store-release-gate --all --global

# Install for one specific agent (e.g., claude-code, codex, gemini-cli, antigravity, github-copilot, cursor)
npx skills add mrrajrumel/store-release-gate --skill store-release-gate --agent AGENT_ID
```

**Manual install (no Node.js required):** Copy this repository directory—keeping `SKILL.md`, `commands/`, `schema/`, and `scripts/` at its root—into your agent's project or user-level skills folder. Reopen or refresh the agent if it does not detect the skill right away.

</details>

<details>
<summary><strong>Upload as a skill ZIP (Claude, ChatGPT, or chats without URL import)</strong></summary>

Create a ZIP with `SKILL.md` at the top level alongside `commands/`, `schema/`, `scripts/`, and `assets/` (do **not** wrap them inside an extra `store-release-gate-main/` folder):

- **Claude apps:** Where custom skills are available, enable code execution if required, then open **Customize → Skills → Create skill → Upload a skill**.
- **ChatGPT:** Where Skills uploads are available for your account, open **Skills → Create → Upload from your computer**.
- **Chats without skill uploads or URL reading:** Download and attach [`SKILL.md`](SKILL.md) (or paste its contents) directly into the conversation. This applies the workflow for that chat without installing a persistent skill.

</details>

---

## How It Works

```mermaid
flowchart LR
    A["init (if new DB)"] --> B["release create"]
    B --> C["Analyze checks & screenshots"]
    C --> D["Ask permission → check set"]
    D --> E{"Blockers unresolved?"}
    E -- "Yes" --> F["BLOCKED"]
    F --> C
    E -- "No" --> G["READY"]
```

`list` and `release status` are strictly read-only and compute the gate directly from your tables—existing databases work accurately with **no changes** and no need to re-run `init`. Re-running `init` preserves your releases and recorded evidence while refreshing the stored `release_gate_summary` view for direct SQL queries.

---

## Android vs. Apple Checks (30 Total)

**13 blockers + 2 advisories** per platform (**26 blockers + 4 advisories** total). Exact keys, categories, and titles come directly from [`schema/release_checklist.sql`](schema/release_checklist.sql).

| # | Severity | Android — Google Play (`15`) | Apple — App Store (`15`) |
| ---: | :---: | :--- | :--- |
| 1 | `BLOCKER` | **Build** · `android-signing`<br>Verify Play app signing | **Build** · `apple-signing`<br>Verify distribution signing |
| 2 | `BLOCKER` | **Build** · `android-artifact`<br>Validate release artifact | **Build** · `apple-archive`<br>Validate archive and build metadata |
| 3 | `BLOCKER` | **Build** · `android-target-api`<br>Meet target API requirement | **Build** · `apple-platform-requirements`<br>Meet current SDK and platform requirements |
| 4 | `BLOCKER` | **Privacy** · `android-permissions`<br>Review permissions and SDK access | **Privacy** · `apple-permissions`<br>Verify permission purpose strings |
| 5 | `BLOCKER` | **Privacy** · `android-data-safety`<br>Complete Data safety disclosures | **Privacy** · `apple-privacy-labels`<br>Complete App Privacy details |
| 6 | `BLOCKER` | **Privacy** · `android-privacy-policy`<br>Verify privacy policy | **Privacy** · `apple-privacy-policy`<br>Verify privacy policy URL |
| 7 | `BLOCKER` | **Privacy** · `android-account-deletion`<br>Verify account deletion path | **Privacy** · `apple-account-deletion`<br>Implement in-app account deletion |
| 8 | `BLOCKER` | **Policy** · `android-content-rating`<br>Complete content rating questionnaire | **Policy** · `apple-age-rating`<br>Complete age rating questionnaire |
| 9 | `BLOCKER` | **Policy** · `android-app-access`<br>Provide reviewer access instructions | **Policy** · `apple-review-access`<br>Prepare App Review information |
| 10 | `BLOCKER` | **Listing** · `android-store-listing`<br>Review listing and localized assets | **Listing** · `apple-metadata`<br>Review listing metadata and screenshots |
| 11 | `BLOCKER` | **Policy** · `android-billing`<br>Validate payments and subscriptions | **Business** · `apple-in-app-purchase`<br>Validate in-app purchases |
| 12 | `BLOCKER` | **Listing** · `android-store-presence`<br>Check availability and audience settings | **Policy** · `apple-review-guidelines`<br>Review App Review Guidelines |
| 13 | `BLOCKER` | **Testing** · `android-testing-track`<br>Complete required testing track | **Policy** · `apple-export-compliance`<br>Resolve export compliance |
| 14 | `ADVISORY` | **Testing** · `android-prelaunch-report`<br>Review pre-launch report | **Testing** · `apple-testflight`<br>Review TestFlight feedback |
| 15 | `ADVISORY` | **Release** · `android-rollout`<br>Choose and verify rollout strategy | **Release** · `apple-release-options`<br>Verify release and phased-release settings |

> Store policies, target SDK deadlines, and console requirements change over time. Always confirm current rules in your developer console and the linked official docs on the day you submit.

---

## About

**Store Release Gate** is an open-source release-readiness toolkit built for Android and iOS developers, indie app makers, QA engineers, and mobile release managers who want a careful, permission-gated pre-submission review before hitting submit.

- **What it helps with:** Google Play production/testing-track releases, iOS/iPadOS App Store Connect submissions, privacy & policy reconciliation, reviewer access prep, **app screenshot audit & preparation**, repeated re-analysis after every change, and auditable per-version check records.
- **What it intentionally avoids:** Proceeding without user permission, overwriting original screenshots or binaries, storing secrets, auto-submitting builds, modifying store consoles, or pretending a checklist guarantees store approval.

### Repository layout

```text
store-release-gate/
├── SKILL.md                      # Agent Skill entry point, permission gates & loop
├── commands/
│   ├── android.md                # Google Play release runbook
│   ├── apple.md                  # Apple App Store release runbook
│   └── screenshots.md            # App screenshots audit, prep & re-analysis runbook
├── schema/
│   └── release_checklist.sql     # SQLite schema, view, and 30 seeded checks
├── scripts/
│   └── query_checklist.py        # Standard-library CLI (init, list, release, check)
├── tests/
│   └── test_query_checklist.py   # unittest suite (python3 -m unittest discover -s tests)
└── assets/
    └── hero-banner.svg           # Repository banner
```

---

## FAQ

**Does this tool publish or submit an app?**
No. It tracks local release checks and reports whether blocking items have evidence. Submit and publish through Google Play Console or App Store Connect yourself.

**Does a `READY` result guarantee store approval?**
No. `READY` means only that the blocking checks in your local checklist are resolved. Store review decisions and account-specific requirements still apply.

**Does it handle app screenshots too?**
Yes. Follow [`commands/screenshots.md`](commands/screenshots.md) to inventory existing assets, plan shots/captions, capture or edit with permission, re-analyze every image technically and visually, and record evidence under `android-store-listing` or `apple-metadata`.

**Can I import this into any AI chat using just the GitHub link?**
Yes—any AI chat that can fetch public URLs or import from GitHub can read `https://github.com/mrrajrumel/store-release-gate` (or the raw `SKILL.md` URL) to guide your review. If your chat cannot access links or upload skills, attach or paste [`SKILL.md`](SKILL.md). To run the SQLite CLI, you need local file access and Python 3.10+.

**Can a blocking check be marked `not_applicable`?**
Yes, when the requirement genuinely does not apply (for example, account deletion for an app without user accounts). You must provide a clear reason in `--evidence`.

**Should I commit `release-gate.sqlite3`?**
No. It can hold internal release notes and is ignored by `.gitignore`. Keep it outside the repo using `--db PATH` or `STORE_RELEASE_GATE_DB`.

---

## Official Store Guidance

| Google Play (Android) | Apple App Store (iOS / iPadOS) |
| :--- | :--- |
| [Google Play Console Help](https://support.google.com/googleplay/android-developer/) | [App Store Connect Help](https://developer.apple.com/help/app-store-connect/) |
| [Google Play policy center](https://play.google.com/about/developer-content-policy/) | [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) |
| [Android target API requirements](https://support.google.com/googleplay/android-developer/answer/11926878) | [Submit an app for App Review](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-app/) |
| [Add preview assets & screenshots](https://support.google.com/googleplay/android-developer/answer/9866151) | [Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications/) |

---

## Creator & Related Skill Collections

Built by [Rumel Ahmed (`mrrajrumel`)](https://github.com/mrrajrumel) — explore other public AI skill collections:

- [YouTube-SEO](https://github.com/mrrajrumel/YouTube-SEO) — YouTube and social-media workflows for creators.
- [web-security-skills](https://github.com/mrrajrumel/web-security-skills) — defensive security review and hardening skills for systems you own or are authorized to assess.
- [claude-video-skills](https://github.com/mrrajrumel/claude-video-skills) — video creation and editing workflows for AI coding agents.

## License

Copyright (c) 2026 Rumel Ahmed. Released under the [MIT License](LICENSE).
