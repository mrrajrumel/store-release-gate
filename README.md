# Store Release Gate

![Store Release Gate — ship with evidence, not guesswork](assets/hero-banner.svg)

**A practical, evidence-based release checklist for Google Play and the Apple App Store.** The included SQLite database tracks requirements per app version and prevents a release from being marked ready while a blocking check is unresolved.

## What is included

- Platform-specific release guidance for Android and Apple in `commands/`.
- A reusable agent workflow in `SKILL.md`.
- An SQLite schema with 30 actionable checks, official reference links, release records, and auditable check results.
- A dependency-free Python CLI for initializing the database, creating releases, recording evidence, and checking the release gate.

This project is a release-management aid, not a guarantee of store approval. Store requirements change; confirm the linked official guidance and the requirements shown in your developer account before each submission.

## Requirements

- Python 3.10 or later (uses only the Python standard library).

## Quick start

From the repository root, initialize the local database:

```console
python scripts/query_checklist.py init
```

Create a release record. Choose `android` or `apple`, then provide your app identifier, version, and release channel:

```console
python scripts/query_checklist.py release create android com.example.shop 2.4.0 production
```

See the checks for that platform:

```console
python scripts/query_checklist.py list android
```

Record a result using a checklist key printed by `list`. Blocking checks need a `passed` result before the gate opens. Include a short evidence note for traceability:

```console
python scripts/query_checklist.py check set 1 android-signing "passed" --evidence "CI build 842; Play app-signing certificate verified"
```

Review the gate at any time:

```console
python scripts/query_checklist.py release status 1
```

The default database is `release-gate.sqlite3` in the current directory. Keep this local file out of source control; it can contain internal release notes. To use a different path, pass `--db` before the subcommand:

```console
python scripts/query_checklist.py --db C:\release-data\shop.sqlite3 init
```

Run `python scripts/query_checklist.py --help` for all commands. Result statuses are `passed`, `blocked`, `pending`, and `not_applicable`. A blocking check is resolved by `passed` evidence or by `not_applicable` with a clear, evidence-backed reason when the requirement genuinely does not apply to this app.

## Release workflow

1. Read the platform guide: [Android](commands/android.md) or [Apple](commands/apple.md).
2. Initialize the database and create one release record per intended submission.
3. Verify every checklist item against the actual build, listing, policy answers, and review notes.
4. Record `passed` with concrete evidence only after verification. Record blockers and their resolution in the evidence note.
5. Confirm `READY` in the release status output, then submit through the official developer console.
6. Preserve the release record and evidence notes with the build and submission identifiers.

## Sources

Checklist entries link directly to official Google Play and Apple resources. Key references:

- [Google Play Console Help](https://support.google.com/googleplay/android-developer/)
- [Google Play policy center](https://play.google.com/about/developer-content-policy/)
- [Android target API requirements](https://support.google.com/googleplay/android-developer/answer/11926878)
- [App Store Connect Help](https://developer.apple.com/help/app-store-connect/)
- [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [App Store Connect: submit an app](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-app/)

## License

Released under the MIT License. See the repository's license metadata on GitHub.
