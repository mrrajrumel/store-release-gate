<div align="center">

<img src="assets/hero-banner.svg" alt="Store Release Gate — ship with evidence, not guesswork" width="100%">

# Store Release Gate

**Evidence-backed release checklists for Google Play and the Apple App Store, powered by a local SQLite CLI and an Agent Skill.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](scripts/query_checklist.py)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-111827.svg)](https://agentskills.io/specification)

</div>

> **Note:** Store Release Gate tracks local checklist evidence only. It does **not** upload, submit, or publish apps, and a `READY` result **does not guarantee store approval**.

---

## Quick Start

Requires **Python 3.10+** (standard library only; use `python` instead of `python3` if your system maps Python 3 to `python`).

### 1. Initialize the database

```console
python3 scripts/query_checklist.py init
```

Creates `release-gate.sqlite3` in the current directory and seeds all 30 checks (15 Android, 15 Apple). Pass `--db PATH` before any subcommand—or set `STORE_RELEASE_GATE_DB`—to store the database elsewhere.

### 2. Create a release and record checks

```console
# Android (Google Play)
python3 scripts/query_checklist.py release create android com.example.shop 2.4.0 production

# Or Apple (App Store)
python3 scripts/query_checklist.py release create apple com.example.shop 2.4.0 app-store

# List checks (optionally filter with --category)
python3 scripts/query_checklist.py list android

# Record verified results (replace 1 and check key with values printed by the CLI)
python3 scripts/query_checklist.py check set 1 android-signing passed --evidence "CI build 842; upload key verified"
```

Valid statuses: `passed`, `blocked`, `pending`, and `not_applicable`. Every status except `pending` requires a non-empty `--evidence` note.

### 3. Check the release gate

```console
python3 scripts/query_checklist.py release status 1
```

The gate prints `READY` when every blocking check is `passed` or evidenced as `not_applicable`, and `BLOCKED` otherwise. Advisory checks are reported separately. Run `python3 scripts/query_checklist.py --help` for full CLI options.

See the [Android release runbook](commands/android.md) and [Apple App Store release runbook](commands/apple.md) for platform-specific steps.

---

## How It Works

```mermaid
flowchart LR
    A["init"] --> B["release create"]
    B --> C["check set (with evidence)"]
    C --> D{"Blockers unresolved?"}
    D -- "No" --> E["READY"]
    D -- "Yes" --> F["BLOCKED"]
    F --> C
```

Re-running `init` on an existing database keeps your releases and check results intact while refreshing the `release_gate_summary` view.

---

## Android vs. Apple Checks (30 Total)

Each platform has **15 checks**: **13 blockers** and **2 advisories**.

| # | Severity | Android — Google Play (`15`) | Apple — App Store (`15`) |
| ---: | :---: | :--- | :--- |
| 1 | Blocker | **Build** · `android-signing` — Verify Play app signing | **Build** · `apple-signing` — Verify distribution signing |
| 2 | Blocker | **Build** · `android-artifact` — Validate release artifact | **Build** · `apple-archive` — Validate archive and build metadata |
| 3 | Blocker | **Build** · `android-target-api` — Meet target API requirement | **Build** · `apple-platform-requirements` — Meet current SDK and platform requirements |
| 4 | Blocker | **Privacy** · `android-permissions` — Review permissions and SDK access | **Privacy** · `apple-permissions` — Verify permission purpose strings |
| 5 | Blocker | **Privacy** · `android-data-safety` — Complete Data safety disclosures | **Privacy** · `apple-privacy-labels` — Complete App Privacy details |
| 6 | Blocker | **Privacy** · `android-privacy-policy` — Verify privacy policy | **Privacy** · `apple-privacy-policy` — Verify privacy policy URL |
| 7 | Blocker | **Privacy** · `android-account-deletion` — Verify account deletion path | **Privacy** · `apple-account-deletion` — Implement in-app account deletion |
| 8 | Blocker | **Policy** · `android-content-rating` — Complete content rating questionnaire | **Policy** · `apple-age-rating` — Complete age rating questionnaire |
| 9 | Blocker | **Policy** · `android-app-access` — Provide reviewer access instructions | **Policy** · `apple-review-access` — Prepare App Review information |
| 10 | Blocker | **Listing** · `android-store-listing` — Review listing and localized assets | **Listing** · `apple-metadata` — Review listing metadata and screenshots |
| 11 | Blocker | **Policy** · `android-billing` — Validate payments and subscriptions | **Business** · `apple-in-app-purchase` — Validate in-app purchases |
| 12 | Blocker | **Listing** · `android-store-presence` — Check availability and audience settings | **Policy** · `apple-review-guidelines` — Review App Review Guidelines |
| 13 | Blocker | **Testing** · `android-testing-track` — Complete required testing track | **Policy** · `apple-export-compliance` — Resolve export compliance |
| 14 | Advisory | **Testing** · `android-prelaunch-report` — Review pre-launch report | **Testing** · `apple-testflight` — Review TestFlight feedback |
| 15 | Advisory | **Release** · `android-rollout` — Choose and verify rollout strategy | **Release** · `apple-release-options` — Verify release and phased-release settings |

Store policies, target SDK deadlines, and console requirements can change. Confirm current requirements in your developer account and the official documentation before submitting.

---

## Install as an Agent Skill

<details>
<summary><strong>Install in a coding agent (<code>npx skills</code> or manual copy)</strong></summary>

The root-level [`SKILL.md`](SKILL.md) follows the open [Agent Skills specification](https://agentskills.io/specification). Install it with the community Skills CLI (`npx skills`, requires Node.js):

```console
# Preview the skill before installing
npx skills add mrrajrumel/store-release-gate --list

# Install to detected agents for the current project
npx skills add mrrajrumel/store-release-gate

# Install to all supported agents (project or global)
npx skills add mrrajrumel/store-release-gate --all
npx skills add mrrajrumel/store-release-gate --all --global

# Install for one specific agent (e.g., claude-code, codex, gemini-cli, antigravity, github-copilot, cursor)
npx skills add mrrajrumel/store-release-gate --skill store-release-gate --agent AGENT_ID
```

**Manual install (no Node.js required):** copy this repository's directory—keeping `SKILL.md`, `commands/`, `schema/`, and `scripts/` at its root—into your agent's project or user-level skills directory. Refresh or reopen the agent if it does not detect the skill immediately.

</details>

<details>
<summary><strong>Import into a chat app (Claude, ChatGPT, or plain chat)</strong></summary>

Create a ZIP with `SKILL.md` at the top level alongside `commands/`, `schema/`, `scripts/`, and `assets/` (do **not** wrap them inside an extra `store-release-gate-main/` folder).

- **Claude apps:** where custom skills are available, enable code execution if required, then open **Customize → Skills → Create skill → Upload a skill**.
- **ChatGPT:** where Skills uploads are available for your account, open **Skills → Create → Upload from your computer**.
- **Chats without skill uploads:** attach or paste [`SKILL.md`](SKILL.md) into the conversation and ask the assistant to follow it (applies to that conversation only).

Chat-app uploads provide release guidance. Running `scripts/query_checklist.py` and writing to a local SQLite database require an environment with access to the repository files and a local Python runtime.

</details>

---

## FAQ

**Does this tool publish or submit an app?**
No. It records local release checks and reports whether blocking items have evidence. Submit and publish through Google Play Console or App Store Connect yourself.

**Does a `READY` result guarantee store approval?**
No. `READY` means only that the blocking checks in this local checklist are resolved. Store review and account-specific requirements still apply.

**Can a blocking check be marked `not_applicable`?**
Yes, when a requirement genuinely does not apply to the app (for example, account deletion for an app without user accounts). Provide a clear reason in `--evidence`.

**Should I commit `release-gate.sqlite3`?**
No. It can contain internal release notes and is ignored by `.gitignore`. Keep it outside the repository using `--db` or `STORE_RELEASE_GATE_DB`.

---

## Official Store Guidance

- [Google Play Console Help](https://support.google.com/googleplay/android-developer/)
- [Google Play policy center](https://play.google.com/about/developer-content-policy/)
- [Android target API requirements](https://support.google.com/googleplay/android-developer/answer/11926878)
- [App Store Connect Help](https://developer.apple.com/help/app-store-connect/)
- [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [Submit an app for App Review](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-app/)

## Related Skill Collections

Created by [Rumel Ahmed (`mrrajrumel`)](https://github.com/mrrajrumel):

- [YouTube-SEO](https://github.com/mrrajrumel/YouTube-SEO) — YouTube and social-media workflows for creators.
- [web-security-skills](https://github.com/mrrajrumel/web-security-skills) — defensive security review and hardening skills for authorized assessments.
- [claude-video-skills](https://github.com/mrrajrumel/claude-video-skills) — video creation and editing workflows for AI coding agents.

## License

Copyright (c) 2026 Rumel Ahmed. Released under the [MIT License](LICENSE).
