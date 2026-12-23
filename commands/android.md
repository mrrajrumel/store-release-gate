---
description: Google Play release runbook - verify build, policy, privacy, listing, and rollout with evidence.
---

# Google Play release runbook

Use this runbook for an Android submission to Google Play. Store policies, target API deadlines, testing eligibility, and console requirements can change; confirm the current requirements in Play Console and the linked official documentation on the day of submission.

> **Permission & re-analysis rule:** Ask explicit user permission before running commands, editing app/listing files, capturing or modifying screenshots, or writing to SQLite. Re-analyze affected checks after every change.

## 1. Identify the candidate

- Record the application ID, `versionName`, `versionCode`, release track, CI run, and the SHA-256 digest of the candidate AAB.
- Confirm the artifact was built from the intended commit and uses the expected production configuration.
- Install the release-signed artifact and exercise sign-in, purchase, restore, notifications, deep links, and any sensitive-data flows on representative devices.

## 2. Verify build and access

- Check Play App Signing and the upload key. Keep private keys and credentials outside this repository.
- Check the current target API deadline and the app's target SDK.
- Resolve Play Console pre-launch report crashes, compatibility failures, and high-impact warnings.
- Provide working review credentials and steps for any gated, subscription, location-dependent, or otherwise restricted feature.

References: [Android App Bundle](https://developer.android.com/guide/app-bundle), [Play App Signing](https://support.google.com/googleplay/android-developer/answer/9842756), [target API requirements](https://support.google.com/googleplay/android-developer/answer/11926878), [pre-launch reports](https://support.google.com/googleplay/android-developer/answer/9844486).

## 3. Reconcile policy and privacy

- Inspect the merged manifest and SDK inventory. Remove unnecessary permissions; explain sensitive access in context.
- Compare Data safety answers and the privacy policy with actual collection, sharing, retention, deletion, and SDK behavior.
- Complete the content-rating questionnaire and ensure target-audience and advertising declarations are accurate.
- If users can create accounts, verify the in-app deletion path and the required external deletion resource.
- Validate digital-goods billing, subscription terms, cancellation, and restore behavior against current Play billing rules.

References: [permissions](https://support.google.com/googleplay/android-developer/answer/9888170), [Data safety](https://support.google.com/googleplay/android-developer/answer/10787469), [privacy policy](https://support.google.com/googleplay/android-developer/answer/10144311), [account deletion](https://support.google.com/googleplay/android-developer/answer/13327111), [payments policy](https://support.google.com/googleplay/android-developer/answer/10281818).

## 4. Review the store listing and release

- Preview the listing on phone and tablet. Check localized descriptions, icon, screenshots, feature graphic, contact details, and claims against the actual app using the [app screenshots runbook](screenshots.md) (ask permission before capturing/editing any assets, and re-analyze every image after changes).
- Confirm country and device availability, tester eligibility, staged rollout percentage, release notes, and managed publishing settings.
- Verify all required testing tracks and account-specific production-access requirements are complete.
- Check the final release status in the database (`list`, `release list`, `check list`, and `release status` are read-only and work on existing databases without changes). Submit only when the gate reports `READY`—every blocking check must be `passed` or marked `not_applicable` with a concise, evidence-backed reason when it genuinely does not apply.

References: [store listing](https://support.google.com/googleplay/android-developer/answer/9866151), [testing requirements](https://support.google.com/googleplay/android-developer/answer/14151465), [country availability](https://support.google.com/googleplay/android-developer/answer/7550024), [managed publishing](https://support.google.com/googleplay/android-developer/answer/9859654), [release management](https://support.google.com/googleplay/android-developer/answer/9859348).

## Gate commands

Ask user permission before running `init`, `release create`, or `check set` on the database. Re-run `release status` after every change.

These commands assume the current directory is `<skill-dir>`, the folder that contains `SKILL.md`. From anywhere else, use the full path (`python3 <skill-dir>/scripts/query_checklist.py ...`). The database is created in the current directory unless you pass `--db PATH` before the subcommand or set `STORE_RELEASE_GATE_DB`.

```console
python3 scripts/query_checklist.py init
python3 scripts/query_checklist.py release create android com.example.shop 2.4.0 production
python3 scripts/query_checklist.py list android
python3 scripts/query_checklist.py check set RELEASE_ID android-signing passed --evidence "Upload key verified; CI run 842; artifact SHA-256 recorded"
python3 scripts/query_checklist.py check list RELEASE_ID
python3 scripts/query_checklist.py release status RELEASE_ID
```

Replace the example app ID and version with the real release values. Replace `RELEASE_ID` and checklist key with values returned by the CLI; `release list` shows the IDs of existing releases, and `check list RELEASE_ID` shows every recorded status and evidence note.
