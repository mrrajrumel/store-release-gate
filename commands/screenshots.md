---
description: App screenshots runbook - audit, plan, capture, and re-verify store listing images.
---

# App screenshots and listing assets runbook

Use this runbook to audit, plan, capture, edit, and re-verify app screenshots (and related store imagery such as feature graphics) for Google Play and the Apple App Store.

> **Always follow the permission & re-analysis loop:** ask explicit user permission before running capture tools, generating/editing images, resizing/exporting files, or overwriting assets—and re-analyze **every** asset after **every** change.

Store image specs, device classes, required counts, and format rules change over time. Always verify current requirements in the official documentation and your developer console on the day of submission instead of relying on memorized pixel sizes.

## Official screenshot specifications

- **Google Play:** [Add preview assets to showcase your app](https://support.google.com/googleplay/android-developer/answer/9866151) (covers phone, tablet, foldable, Chromebook, Android TV, Wear OS, Android Automotive OS, Android XR, feature graphic, and app icon requirements, including PNG/JPEG format and no-alpha rules).
- **Apple App Store:** [App Store Connect screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications/) (covers required and optional display sizes, orientation rules, max counts, and accepted formats across iPhone, iPad, Mac, Apple TV, Apple Watch, and Apple Vision Pro).
- **App Store metadata context:** [Manage app information](https://developer.apple.com/help/app-store-connect/create-an-app-record/view-and-edit-app-information).

## 1. Inventory and analyze existing assets

- List all existing screenshots, feature graphics, icons, localizations, device folders, orientations, and file metadata (format, pixel dimensions, aspect ratio, file size, alpha channel).
- Compare against:
  - Target store (`android`, `apple`, or both) and supported device types (phone, tablet, foldable, watch, TV, desktop, etc.).
  - Exact features and UI in the **submitted release candidate** (not an older version or design mockup).
  - Target store locales (ensure every promised localization has accurate UI language and captions).
- Report gaps, outdated screens, spec mismatches, and policy risks.
- **Permission gate:** ask the user to confirm target device classes, locales, orientation strategy, and whether to audit existing shots only or prepare new/updated ones.

## 2. Plan shot list and copy

- Design a concise sequence led by the app's core user value (first 1–3 screenshots matter most in store discovery).
- Tie every screenshot to a real, reachable screen in the candidate build.
- Keep captions short, factual, and free of unverified claims (avoid unverifiable rankings like "#1", fabricated reviews/awards, misleading prices, or competitor logos/marks).
- Plan clean demo data with **no real personal data, emails, tokens, API keys, or debug banners**.
- Check whether any in-app purchase / subscription review screenshot is also needed for App Store Connect.
- **Permission gate:** present the proposed shot list, headlines/captions, demo data plan, and output directory. Wait for approval before capturing or generating files.

## 3. Capture or prepare screenshots (with permission)

- Keep original captures untouched in a separate backup folder; never overwrite originals without explicit approval.
- Only run simulators/emulators, screenshot scripts, layout frames, cropping, resizing, or image-export commands **after** the user approves the exact action.
- Export in store-accepted formats without unintended transparency/alpha channels (verify against the official spec page linked above).
- Maintain consistent visual framing, typography, spacing, and orientation across each device set.

## 4. Inspect and re-analyze every asset (repeat until clean)

Inspect **every single** exported image—do not spot-check only the first file.

**Technical checks**
- File format and color profile/alpha match current store rules (e.g., no unintended transparency).
- Pixel dimensions, aspect ratio, orientation, and file size match the official target device slot.
- Sharpness/resolution is crisp (no stretched, blurry, or pixelated UI).

**Visual & content checks**
- Actual UI matches the candidate build (no removed features, broken layouts, clipped text, overlapping controls, or placeholder copy).
- Captions are readable at thumbnail size with strong contrast, safe margins, and zero typos.
- UI language and caption language match the target store locale.
- Status bar, battery/network indicators, and system chrome look clean and free of clutter or debug overlays.
- No personal data, real credentials, secrets, watermarks, or third-party trademarks without permission.

**Policy & truthfulness checks**
- Every shown feature, price, subscription term, or benefit actually works in the submitted build.
- Screenshots reflect genuine in-app experience (do not misrepresent behavior or hide required disclosures).

**Re-analysis loop:** if any asset fails a check, report the exact file and issue, **ask permission** before fixing or regenerating it, then **re-run this full inspection** on the updated set. Repeat until zero issues remain.

## 5. Record evidence (with permission)

Propose concise, factual evidence notes and **ask permission** before writing to the SQLite database:

- **Google Play (`android-store-listing`):** note device sets, locales, count, spec verification date, and location/build commit (never secrets or binaries inside the checklist repo).
- **Apple App Store (`apple-metadata`):** note display sizes, locales, count, spec verification date, and build commit.
- Cross-check device renders in `android-prelaunch-report` (Android) or `apple-testflight` (Apple) when available.

Run these from `<skill-dir>` (the folder that contains `SKILL.md`), or use the full path to the script. Repeat `--db PATH` before `check` if your database is not in the current directory.

```console
python3 scripts/query_checklist.py check set RELEASE_ID android-store-listing passed --evidence "Phone + tablet screenshots verified against Play preview specs and build commit ABC123"
python3 scripts/query_checklist.py check set RELEASE_ID apple-metadata passed --evidence "iPhone + iPad screenshots verified against App Store Connect specs and build commit ABC123"
```

After recording, re-run read-only `python3 scripts/query_checklist.py release status RELEASE_ID` and re-analyze the gate output.
