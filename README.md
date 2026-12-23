# Store Release Gate

![Store Release Gate — ship with evidence, not guesswork](assets/hero-banner.svg)

**Store Release Gate is an open-source Android and iOS app release-readiness checklist for Google Play and the Apple App Store.** It helps app developers and release teams verify a specific app version, record evidence, find submission blockers, and decide whether a build is ready to submit.

Use the included **Agent Skill** to guide a release review in a compatible AI coding agent. Use the local **Python and SQLite CLI** to track checks, evidence notes, and readiness for each release. It does not submit, approve, or publish your app.

## What it checks

- **Android and Google Play:** app signing, Android App Bundle, target API, permissions, Data safety, privacy policy, reviewer access, content ratings, store listing, billing, account deletion, testing tracks, and rollout.
- **iPhone and iPad apps:** distribution signing, archive and SDK requirements, App Review Guidelines, App Privacy details, purpose strings, account deletion, reviewer access, age ratings, export compliance, in-app purchases, listing metadata, and release options.
- **Release evidence:** versioned release records, per-check results, source links to current official store guidance, and a clear `READY` or `BLOCKED` status.

There are 30 seeded checks: 15 for Android and 15 for Apple. Store policies, target SDK deadlines, and console requirements can change; confirm current requirements in your developer account and the linked official documentation before submitting.

## Quick start: run the release checklist

Requirements: Python 3.10 or later. The CLI uses only the Python standard library.

Initialize the local SQLite database from the repository root:

```console
python scripts/query_checklist.py init
```

Create one release record for the app version and destination you intend to submit:

```console
python scripts/query_checklist.py release create android com.example.shop 2.4.0 production
```

For an Apple App Store submission, use `apple` and your bundle ID:

```console
python scripts/query_checklist.py release create apple com.example.shop 2.4.0 app-store
```

List checks for a platform:

```console
python scripts/query_checklist.py list android
python scripts/query_checklist.py list apple
```

Record a check only after verifying it. Include a short note describing the evidence:

```console
python scripts/query_checklist.py check set 1 android-signing passed --evidence "CI build 842; upload key verified"
```

Use `blocked` for a known problem, `pending` for unfinished work, or `not_applicable` only when the requirement genuinely does not apply; a non-pending result needs an evidence note. Then review the gate:

```console
python scripts/query_checklist.py release status 1
```

The gate reports `READY` when no blocking checks remain unresolved. Advisory checks are reported separately. Use the release ID and check keys printed by the CLI for your own app; `1` and `android-signing` above are examples.

The default database is `release-gate.sqlite3` in the current directory. It can contain internal release notes, so do not commit it. Set a custom path with `--db` before the command:

```console
python scripts/query_checklist.py --db path/to/shop.sqlite3 init
```

Run `python scripts/query_checklist.py --help` for all commands. See the [Android release runbook](commands/android.md) and [Apple App Store release runbook](commands/apple.md) for platform-specific steps.

## Install the AI skill in a coding agent

The root-level [`SKILL.md`](SKILL.md) follows the open [Agent Skills specification](https://agentskills.io/specification). Install it with the community Skills CLI (`npx skills`); the CLI discovers skills at a repository root and supports many coding agents.

Preview the skill before installing:

```console
npx skills add mrrajrumel/store-release-gate --list
```

Install to the detected agents for the current project:

```console
npx skills add mrrajrumel/store-release-gate
```

Install to all supported agents without interactive prompts, or install for your user account across projects:

```console
npx skills add mrrajrumel/store-release-gate --all
npx skills add mrrajrumel/store-release-gate --all --global
```

To select one agent, replace `AGENT_ID` with a supported ID:

```console
npx skills add mrrajrumel/store-release-gate --skill store-release-gate --agent AGENT_ID
```

Examples of agent IDs include `claude-code`, `codex`, `gemini-cli`, `antigravity`, `github-copilot`, and `cursor`. Choose the ID supported by your installed agent; use `--all` to target all agents supported by the CLI. After installation, reopen or refresh the agent if it does not immediately detect the skill. The Skills CLI requires Node.js; the manual copy and chat-upload options below do not require it.

### GitHub Copilot, VS Code, Claude Code, Codex, Gemini CLI, Cursor, and other agents

The Skills CLI can install the skill into the project or user-level skill directory for supported agents. For example, to install it for GitHub Copilot:

```console
npx skills add mrrajrumel/store-release-gate --skill store-release-gate --agent github-copilot
```

You can also install manually: copy the repository's skill directory, keeping `SKILL.md` at its root, into the skill directory supported by your agent. Follow that agent's documentation for its project and user-level skill paths. Use the included `commands/`, `schema/`, and `scripts/` files when the agent needs to inspect the runbooks or operate the local checklist.

### Import into a chat app

For ChatGPT or Claude apps that provide custom skill uploads, create a ZIP of the repository's skill contents with `SKILL.md` at the top level. Include `commands/`, `schema/`, `scripts/`, and `assets/` so the skill has its supporting files. Do not put an extra `store-release-gate-main/` folder between the ZIP root and `SKILL.md`.

- **Claude apps:** where custom skills are available, enable code execution if required, then open **Customize → Skills → Create skill → Upload a skill**.
- **ChatGPT:** where Skills uploads are available for your account, open **Skills → Create → Upload from your computer**.
- **A chat without saved-skill uploads:** attach or paste [`SKILL.md`](SKILL.md) into the conversation and ask the assistant to follow it. This applies the instructions to that conversation; it does not install a persistent skill.

Chat-app skill uploads provide release guidance. Running the Python CLI and writing to a local SQLite database additionally require an agent or environment with access to this repository's files and a local Python runtime. A hosted chat without local shell or filesystem access cannot operate your local database.

## Who this is for

This project is for Android and iOS developers, indie app makers, QA engineers, and mobile release managers preparing a specific version for Google Play or App Store review. It is useful when you need to:

- prepare a Google Play production, testing-track, or staged release;
- prepare an iOS or iPadOS version for App Store Connect and App Review;
- review app-store metadata, privacy declarations, signing, permissions, billing, or review access;
- maintain an evidence-backed, repeatable pre-submission checklist for each app version.

## Related AI skill collections

Created by [Rumel Ahmed (`mrrajrumel`)](https://github.com/mrrajrumel), a full-stack software engineer and open-source AI skill creator working between Sylhet, Bangladesh, and London, United Kingdom. Explore the other public skill collections:

- [YouTube-SEO](https://github.com/mrrajrumel/YouTube-SEO) — YouTube and social-media workflows for creators.
- [web-security-skills](https://github.com/mrrajrumel/web-security-skills) — defensive security review and hardening skills for code and systems you own or are authorized to assess.
- [claude-video-skills](https://github.com/mrrajrumel/claude-video-skills) — video creation and editing workflows for AI coding agents.

Each collection is a separate repository. To install one of them, use its own README and repository name with the Skills CLI.

## Frequently asked questions

### Does this tool publish or submit an app?

No. It records release checks and reports whether blocking checklist items have evidence. Submit and publish through Google Play Console or App Store Connect yourself.

### Does a `READY` result guarantee store approval?

No. `READY` means only that the blocking checks in this local checklist are resolved. It is not a prediction or guarantee of approval. Store review and account-specific requirements still apply.

### Can I use the skill in a regular AI chat?

Yes, if your chat app supports skill uploads, or by attaching `SKILL.md` to a conversation. Running the SQLite checklist requires local file and Python access; see [Import into a chat app](#import-into-a-chat-app).

## Official store guidance

- [Google Play Console Help](https://support.google.com/googleplay/android-developer/)
- [Google Play policy center](https://play.google.com/about/developer-content-policy/)
- [Android target API requirements](https://support.google.com/googleplay/android-developer/answer/11926878)
- [App Store Connect Help](https://developer.apple.com/help/app-store-connect/)
- [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [Submit an app for App Review](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-app/)

## License

This project is released under the MIT License. Copyright (c) 2026 Rumel Ahmed.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
