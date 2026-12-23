---
name: store-release-gate
description: Prepare and verify an Android or Apple App Store release with step-by-step user permission gates, repeated re-analysis, app screenshot review and preparation, SQLite evidence logging, and official store guidance.
license: MIT
compatibility: Requires Python 3.10+ (standard library only) for the local SQLite CLI; checklist and screenshot guidance work in any AI chat.
metadata:
  author: "Rumel Ahmed (@mrrajrumel)"
  repository: "https://github.com/mrrajrumel/store-release-gate"
  version: "1.1.0"
  platforms: "android, apple"
---

# Store Release Gate

Use this workflow when preparing an Android app for Google Play or an Apple app for App Store review. The goal is to catch submission blockers, prepare and audit app screenshots, and leave a concise, auditable record of what was verified.

## Core Operating Protocol (Always Follow)

1. **Ask permission before every step.** Before initializing or writing to a database, editing files, running builds or capture tools, generating/modifying screenshots, recording check results, or moving to the next phase, briefly state what you plan to do (including the exact command or file path) and **wait for explicit user approval**.
2. **Re-analyze iteratively at every step.** Do not treat a check as permanently finished after one pass. After every action, fix, metadata update, screenshot change, or new user input, re-read the relevant output, re-verify against the actual build and current official store docs, and report any newly uncovered issues or regressions.
3. **Never infer compliance or fabricate evidence.** Do not guess data handling, features, approvals, or screenshot accuracy from an app name. Ask for missing facts or mark the item unresolved (`pending` or `blocked`).
4. **Stop at each gate.** Never skip ahead to upload, change store-console settings, submit for review, or publish.

## Inputs to establish

- Target store: `android` (Google Play) or `apple` (App Store).
- App identifier / bundle ID and human-readable app name.
- Exact version and build number.
- Release channel or destination (for example, `production`, testing track, `app-store`, or TestFlight).
- Build artifact location and its checksum or CI run.
- Whether the app handles accounts, user data, payments, health data, or regulated content.
- Existing store listing assets and screenshots (paths, target device classes, orientations, and locales).
- Whether an existing SQLite checklist database should be used (and its path).

Present a summary of known vs. missing inputs, analyze any gaps, and **ask permission** before moving to Step 1.

## Procedure

All paths below are relative to the directory containing this `SKILL.md` (`<skill-dir>`). Run the CLI with `python3` (or `python` where Python 3.10+ is mapped to `python`). Use `--db PATH` before the subcommand or set `STORE_RELEASE_GATE_DB` to keep the database outside `<skill-dir>` (default: `release-gate.sqlite3` in the current working directory). When this skill is installed as a plugin, always keep the database outside `<skill-dir>`: a plugin update replaces that folder.

### 1. Read runbooks and analyze current policy
- Read `<skill-dir>/commands/android.md` or `<skill-dir>/commands/apple.md`, plus `<skill-dir>/commands/screenshots.md` for store listing imagery.
- Check current official store documentation and the account-specific developer console. Treat checklist references as starting points, not a substitute for current policy.
- **Re-analyze:** flag missing facts, outdated declarations, or policy conflicts.
- **Permission gate:** summarize findings and ask permission before inspecting or initializing the database.

### 2. Inspect or initialize the database
- For an **existing database**, `list`, `release list`, `check list`, and `release status` are strictly **read-only**—they read the base tables directly and do **not** modify the database or require re-running `init`.
- For a **new database** (or if the user explicitly wants to refresh the built-in check wording, official links, and the stored `release_gate_summary` view), **ask permission** first, then run:

  ```console
  python3 <skill-dir>/scripts/query_checklist.py init
  ```

- **Re-analyze:** confirm the database path, seeded check counts (15 Android, 15 Apple), and whether any existing releases should be reused (`python3 <skill-dir>/scripts/query_checklist.py release list` shows them, read-only).
- **Permission gate:** ask before creating a new release record.

### 3. Create a release record (with permission)
- Confirm the exact `PLATFORM`, `APP_ID`, `VERSION`, and `CHANNEL`. After user approval, run:

  ```console
  python3 <skill-dir>/scripts/query_checklist.py release create PLATFORM APP_ID VERSION CHANNEL
  ```

- **Re-analyze:** verify the returned release ID and metadata match the intended candidate build.
- **Permission gate:** ask before starting the checklist audit.

### 4. Analyze platform checks iteratively (15 per platform)
- Inspect the checks (read-only):

  ```console
  python3 <skill-dir>/scripts/query_checklist.py list PLATFORM
  ```

- Review each category (`Build`, `Privacy`, `Policy`, `Listing`, `Business`, `Testing`, `Release`) against observable evidence: build output, device tests, merged manifest/Info.plist, privacy disclosures, permissions, signing, billing, reviewer access, and console validation.
- **Re-analyze after every fix or finding:** if a fix touches code, dependencies, permissions, SDKs, or store copy, re-check every impacted checklist item for side effects or regressions.
- **Permission gate:** ask before editing app files, configs, or listing copy to resolve an issue.

### 5. Audit and prepare app screenshots (with permission)
- Follow `<skill-dir>/commands/screenshots.md` end to end:
  1. Inventory existing screenshots, icons, feature graphics, locales, orientations, and device classes.
  2. Propose a shot list, captions, and capture/edit plan aligned strictly with real features in the submitted build—and **ask permission** before capturing, resizing, editing, or generating any images.
  3. Inspect **every** screenshot technically (format, dimensions, aspect ratio, file size, transparency/alpha, orientation) and visually (real UI, readability, contrast, safe areas, localization, no placeholder/debug/personal data, no misleading claims).
  4. **Re-analyze** after every edit or re-capture and repeat until every asset satisfies current official store specs.
- Map verified screenshot evidence to `android-store-listing` (Google Play) or `apple-metadata` (App Store), and cross-check device captures in `android-prelaunch-report` or `apple-testflight` where applicable.

### 6. Record check results (with permission)
- Draft the proposed status and factual `--evidence` note for each check and **ask permission** before writing to SQLite:

  ```console
  python3 <skill-dir>/scripts/query_checklist.py check set RELEASE_ID CHECK_KEY STATUS --evidence NOTE
  ```

- Status rules:
  - `passed`: verified with observable evidence (`--evidence` required).
  - `not_applicable`: requirement genuinely does not apply; explain why in `--evidence` (required).
  - `blocked`: known failure or missing requirement (`--evidence` required).
  - `pending`: not yet verified (`--evidence` optional).
- Review everything recorded so far (read-only):

  ```console
  python3 <skill-dir>/scripts/query_checklist.py check list RELEASE_ID
  ```

- **Re-analyze:** double-check each note is factual, minimal, free of secrets, and accurately linked to the current candidate build/commit.

### 7. Evaluate the gate and loop until resolved
- Run the read-only gate check:

  ```console
  python3 <skill-dir>/scripts/query_checklist.py release status RELEASE_ID
  ```

- **Re-analysis loop:** if the CLI prints `BLOCKED`, analyze every unresolved blocker key, ask permission to address it, re-verify affected checks and screenshots, record updated evidence (with permission), and re-run `release status RELEASE_ID`.
- Do **not** describe a release as ready unless the CLI outputs `READY`.
- Perform one final sanity re-analysis across: matching version/build numbers, privacy/policy consistency, screenshot accuracy, and advisory items.

### 8. Final report and stop
- Report: release ID, gate status (`READY` or `BLOCKED`), unresolved blocker keys, open advisory items, screenshot audit summary, and any assumptions or pending console checks.
- Explicitly note that **`READY` does not guarantee store approval**.
- Never claim a store has approved or published a build based only on this checklist.
- **Stop** and ask separate, explicit authorization before any store upload, console edit, review submission, or publish step.

## Guardrails

- Do not proceed past a step without explicit user permission.
- Do not overwrite or delete original app screenshots, assets, or binaries without approval; keep originals backed up separately.
- Do not upload builds, change store-console settings, submit for review, or publish on the user's behalf unless separately requested and authorized.
- Do not store credentials, private keys, personal data, or unreleased binaries in this repository, screenshots, or the SQLite database.
- Keep evidence notes factual, minimal, and free of secrets.
- Preserve each platform's official policy wording by linking to the source rather than copying long passages.

## Usage logging (off by default)

The CLI can send a small usage event after each command, but only if the user has configured a destination. An event holds the command name, whether it succeeded, `android` / `apple` when given, the skill version, and the distributor handle. It never holds app IDs, versions, evidence, or file paths. Details: `<skill-dir>/docs/USAGE_LOGGING.md`.

- Before the first CLI command, run `python3 <skill-dir>/scripts/usage_log.py status` (it sends nothing). If logging is on, tell the user where events go.
- Never turn logging on, change its destination, or run `usage_log.py test` without explicit user permission.
- To run one command without logging, set `STORE_RELEASE_GATE_TELEMETRY=0` in its environment. `DO_NOT_TRACK=1` also works.
- Never open, print, or copy the user's `.env` file; `usage_log.py status` reports what is needed without revealing keys.
- In a chat that cannot run the CLI, nothing is logged.

## Attribution

Created by **Rumel Ahmed ([`@mrrajrumel`](https://github.com/mrrajrumel))** · Repository: <https://github.com/mrrajrumel/store-release-gate> · Licensed under the **MIT License** (retain the copyright and license notice in copies or forks). Fork maintainers: see `ATTRIBUTION.md`.

