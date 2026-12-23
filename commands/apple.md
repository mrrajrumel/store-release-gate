---
description: Apple App Store release runbook - verify archive, policy, privacy, listing, and release settings with evidence.
---

# Apple App Store release runbook

Use this runbook for a submission through App Store Connect. App Review rules, SDK submission dates, export-compliance questions, and account requirements can change; confirm current requirements in App Store Connect and Apple's official documentation on the day of submission.

> **Permission & re-analysis rule:** Ask explicit user permission before running commands, editing app/listing files, capturing or modifying screenshots, or writing to SQLite. Re-analyze affected checks after every change.

## 1. Identify and validate the archive

- Record the bundle ID, marketing version, build number, Xcode/SDK version, CI run, and archive digest.
- Confirm the archive is built from the intended commit, signed for the correct team, and uploaded to the intended App Store Connect app.
- Install and test the exact candidate on supported device and OS combinations. Exercise sign-in, purchases, restore, notifications, and privacy-sensitive flows.
- Check Apple's current minimum SDK and Xcode submission requirements.

References: [upload builds](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds/), [upcoming requirements](https://developer.apple.com/news/upcoming-requirements/), [certificates and signing](https://developer.apple.com/help/account/certificates/certificates-overview).

## 2. Review privacy, policy, and review access

- Compare App Privacy responses with data handled by the app and every integrated SDK, including tracking and linked data.
- Verify the privacy-policy URL works and the policy is accessible in the app.
- Check permission purpose strings and request sensitive access only when needed and in context.
- If users can create accounts, provide an in-app way to initiate account deletion.
- Re-read the current App Review Guidelines for the app's category and business model.
- Provide working demo credentials, reviewer contact details, and clear steps for features that are not immediately accessible.
- Resolve encryption and export-compliance questions for this build; provide classification documents when required.

References: [App Privacy details](https://developer.apple.com/app-store/app-privacy-details/), [account deletion](https://developer.apple.com/support/offering-account-deletion-in-your-app/), [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/), [review information](https://developer.apple.com/help/app-store-connect/reference/app-review-information/), [export compliance](https://developer.apple.com/help/app-store-connect/manage-app-information/overview-of-export-compliance/).

## 3. Review listing and commercial flows

- Verify name, subtitle, description, keywords, category, age rating, support URL, privacy URL, and localized screenshots using the [app screenshots runbook](screenshots.md) (ask permission before capturing/editing any assets, and re-analyze every image after changes).
- Ensure listing imagery and claims describe the submitted build and do not show unsupported features.
- Test in-app purchases, subscription disclosures, purchase, restore, and any required review screenshots.
- Confirm territory availability, price, release method, and phased-release selection.
- Review TestFlight feedback and crash reports for the release candidate.

References: [app information](https://developer.apple.com/help/app-store-connect/create-an-app-record/view-and-edit-app-information), [screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications/), [age rating](https://developer.apple.com/help/app-store-connect/manage-app-information/set-an-app-age-rating/), [in-app purchases](https://developer.apple.com/help/app-store-connect/configure-in-app-purchase-settings/overview-for-configuring-in-app-purchases), [phased release](https://developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases).

## Gate commands

Ask user permission before running `init`, `release create`, or `check set` on the database. `list`, `release list`, `check list`, and `release status` are read-only and work on existing databases without changes. Re-run `release status` after every change.

These commands assume the current directory is `<skill-dir>`, the folder that contains `SKILL.md`. From anywhere else, use the full path (`python3 <skill-dir>/scripts/query_checklist.py ...`). The database is created in the current directory unless you pass `--db PATH` before the subcommand or set `STORE_RELEASE_GATE_DB`.

```console
python3 scripts/query_checklist.py init
python3 scripts/query_checklist.py release create apple com.example.shop 2.4.0 app-store
python3 scripts/query_checklist.py list apple
python3 scripts/query_checklist.py check set RELEASE_ID apple-signing passed --evidence "Organizer validation passed; distribution team and profile verified"
python3 scripts/query_checklist.py check list RELEASE_ID
python3 scripts/query_checklist.py release status RELEASE_ID
```

Replace the example bundle ID and version with the actual release values. Replace `RELEASE_ID` and checklist key with values returned by the CLI; `release list` shows the IDs of existing releases, and `check list RELEASE_ID` shows every recorded status and evidence note.
