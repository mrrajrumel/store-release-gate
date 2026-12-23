---
name: store-release-gate
description: Prepare and verify an Android or Apple App Store release using a versioned checklist, SQLite evidence log, and official store guidance.
---

# Store Release Gate

Use this workflow when preparing an Android app for Google Play or an Apple app for App Store review. The goal is to catch submission blockers and leave a concise, auditable record of what was verified.

## Inputs to establish

- Target store: `android` (Google Play) or `apple` (App Store).
- App identifier and human-readable app name.
- Exact version and build number.
- Release channel or destination (for example, production, TestFlight, or phased release).
- Build artifact location and its checksum or CI run.
- Whether the app handles accounts, user data, payments, health data, or regulated content.

Do not infer compliance, data handling, or feature behavior from an app name. Ask for the missing facts or mark them unresolved.

## Procedure

1. Read the matching platform guide in `commands/`.
2. Check current official store documentation and the account-specific console. Treat checklist references as starting points, not a substitute for current policy.
3. Initialize the local database if needed:

   ```console
   python scripts/query_checklist.py init
   ```

4. Create a release record using the exact app identifier, version, and channel:

   ```console
   python scripts/query_checklist.py release create PLATFORM APP_ID VERSION CHANNEL
   ```

5. List the platform checks and verify each against observable evidence: build output, device tests, listing preview, privacy disclosures, permissions, signing configuration, and console validation.
6. Record each result with `check set RELEASE_ID CHECK_KEY STATUS --evidence NOTE`. Use `passed` only when verified. Use `blocked` for a known failure, `pending` for unverified work, and `not_applicable` only when the check genuinely does not apply; explain why in the evidence.
7. Query `release status RELEASE_ID`. Do not describe a release as ready unless the CLI reports `READY`. A blocked gate means unresolved blocking checks remain.
8. Report the release ID, gate status, unresolved blocker keys, and any advisory items. Never claim that a store has approved or published a build based only on this checklist.

## Guardrails

- Do not upload builds, change store-console settings, submit for review, or publish on the user's behalf unless separately requested and authorized.
- Do not store credentials, private keys, personal data, or unreleased binaries in this repository or its SQLite database.
- Keep evidence notes factual, minimal, and free of secrets.
- Preserve the platform's official policy wording by linking to the source rather than copying long passages.
