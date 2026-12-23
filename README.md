<div align="center">

<!-- ===================================================================== -->
<!-- 1. HERO BANNER, AUTO-TYPING TAGLINE & METRIC BADGES                   -->
<!-- ===================================================================== -->
<img src="assets/hero-banner.svg" alt="Store Release Gate — ship with evidence, not guesswork" width="100%" />

<h1>Store Release Gate</h1>

<p align="center">
  <a href="https://github.com/mrrajrumel/store-release-gate">
    <img src="https://readme-typing-svg.demolab.com?font=Inter&weight=700&size=16&duration=2800&pause=900&color=56E0C1&center=true&vCenter=true&width=720&lines=AI+Agent+Skill+%26+Plugin+for+Google+Play+%26+Apple+App+Store;30+Official-Source+Checks+%E2%80%A2+Local+SQLite+Evidence+Log+%E2%80%A2+READY%2FBLOCKED+Gate;Permission-Gated+Steps+%E2%80%A2+Iterative+Re-Analysis+%E2%80%A2+App+Screenshots+Runbook;Works+in+Claude%2C+ChatGPT%2C+Gemini%2C+Cursor%2C+Copilot%2C+Codex+%26+Any+AI+Chat" alt="Store Release Gate Tagline" />
  </a>
</p>

<p align="center">
  <strong>AI Agent Skill + local checklist for Google Play and Apple App Store release readiness. 30 checks, evidence log, READY/BLOCKED gate.</strong>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-168b6c?style=flat-square&logo=opensourceinitiative&logoColor=white" alt="License: MIT" /></a>
  <a href="scripts/query_checklist.py"><img src="https://img.shields.io/badge/Python-3.10%2B-172c3c?style=flat-square&logo=python&logoColor=56e0c1" alt="Python 3.10+" /></a>
  <a href="#all-30-release-checks"><img src="https://img.shields.io/badge/Checks-30_(15_Android_%C2%B7_15_Apple)-168b6c?style=flat-square" alt="30 Release Checks" /></a>
  <a href="SKILL.md"><img src="https://img.shields.io/badge/Agent_Skill-SKILL.md-101b2d?style=flat-square&logo=github&logoColor=56e0c1" alt="Agent Skill" /></a>
  <a href="https://github.com/mrrajrumel/store-release-gate/stargazers"><img src="https://img.shields.io/github/stars/mrrajrumel/store-release-gate?style=flat-square&color=172c3c&labelColor=101b2d" alt="GitHub Stars" /></a>
</p>

<p align="center">
  <a href="#quick-start"><img src="https://img.shields.io/badge/Quick_Start-3_Steps-168b6c?style=for-the-badge" alt="Quick Start" /></a>
  <a href="#use-on-any-ai-platform"><img src="https://img.shields.io/badge/Import_in_Any_AI_Chat-GitHub_Link-172c3c?style=for-the-badge&logo=github&logoColor=56e0c1" alt="Import in Any AI Chat" /></a>
  <a href="commands/screenshots.md"><img src="https://img.shields.io/badge/App_Screenshots-Runbook-101b2d?style=for-the-badge" alt="App Screenshots Runbook" /></a>
</p>

</div>

<!-- Notice Card (Full-width single column — never squishes on mobile) -->
<table width="100%" bgcolor="#101b2d" border="0" cellpadding="18" cellspacing="0">
  <tr>
    <td align="center" bgcolor="#101b2d">
      <p><strong>IMPORTANT — Local Evidence Gate Only</strong></p>
      <p>Store Release Gate does <strong>not</strong> upload builds, edit store consoles, submit for review, or publish apps.<br />
      A <strong><code>READY</code></strong> result means only that blocking checks in your local checklist have recorded evidence — <strong>it does not guarantee store approval.</strong></p>
    </td>
  </tr>
</table>

<br />

<!-- ===================================================================== -->
<!-- 2. SUPPORTED AI PLATFORMS (AUTO-WRAPS CLEANLY ON MOBILE)              -->
<!-- ===================================================================== -->
### <img src="https://img.shields.io/badge/-AI%20Platforms-172c3c?style=flat&logo=openai&logoColor=56e0c1" alt="AI Platforms" /> Works Across AI Chats & Coding Agents

<p align="center">
  <img src="https://img.shields.io/badge/Claude%20%26%20Claude%20Code-101b2d?style=for-the-badge&logo=anthropic&logoColor=D97757" alt="Claude & Claude Code" />
  <img src="https://img.shields.io/badge/Google%20Gemini-101b2d?style=for-the-badge&logo=googlegemini&logoColor=4285F4" alt="Google Gemini" />
  <img src="https://img.shields.io/badge/ChatGPT%20%26%20OpenAI-101b2d?style=for-the-badge&logo=openai&logoColor=10A37F" alt="ChatGPT & OpenAI" />
  <img src="https://img.shields.io/badge/Cursor%20AI-101b2d?style=for-the-badge&logo=visualstudiocode&logoColor=56e0c1" alt="Cursor AI" />
  <img src="https://img.shields.io/badge/GitHub%20Copilot-101b2d?style=for-the-badge&logo=githubcopilot&logoColor=ffffff" alt="GitHub Copilot" />
  <img src="https://img.shields.io/badge/Codex%20%26%20Any%20Agent-101b2d?style=for-the-badge&logo=github&logoColor=56e0c1" alt="Codex & Any Agent" />
</p>

Built as a portable, open-standard [Agent Skill](https://agentskills.io/specification) — drop it into coding agents, upload it as a skill package, or paste the GitHub link into any link-enabled AI chat. Every workflow enforces:

- **Permission at every step:** Asks for your explicit approval before running commands, editing files, capturing/modifying screenshots, or writing to SQLite.
- **Iterative re-analysis:** Re-verifies affected checks, metadata, and screenshots after every change against current official store documentation.
- **App screenshots handled end to end:** Inventories, plans, audits, and verifies store screenshots via [`commands/screenshots.md`](commands/screenshots.md).
- **Existing databases stay untouched:** `list`, `release list`, `check list`, and `release status` are strictly read-only — older databases work accurately with **zero modifications** and no need to re-run `init`.
- **Private by default:** Nothing leaves your machine unless you configure [optional usage logging](docs/USAGE_LOGGING.md).

**New here?** Follow the [step-by-step tutorial](docs/TUTORIAL.md): setup, `.env`, testing, plugin usage, Worker deployment, and token rotation.

---

<!-- ===================================================================== -->
<!-- 3. 3-STEP QUICK START (LOCAL CLI)                                     -->
<!-- ===================================================================== -->
<a id="quick-start"></a>

### <img src="https://img.shields.io/badge/-Quick%20Start-172c3c?style=flat&logo=python&logoColor=56e0c1" alt="Quick Start" /> 3-Step Quick Start (Local SQLite CLI)

Requires **Python 3.10+** (standard library only — zero external dependencies). Use `python` instead of `python3` if Python 3 is mapped to `python` on your system.

<p><img src="https://img.shields.io/badge/STEP%201-Initialize%20Database-168b6c?style=flat-square" alt="Step 1" /> &nbsp;<em>Creates <code>release-gate.sqlite3</code> — skip if you already have a database</em></p>

```console
python3 scripts/query_checklist.py init
```

<sub>Store the database outside the repository with `--db PATH` before any subcommand or via the `STORE_RELEASE_GATE_DB` environment variable (or <a href=".env.example"><code>.env</code></a>). Missing parent folders are created by `init`.</sub>

<br />

<p><img src="https://img.shields.io/badge/STEP%202-Create%20Release%20%26%20Record%20Evidence-168b6c?style=flat-square" alt="Step 2" /></p>

```console
# Google Play (Android)
python3 scripts/query_checklist.py release create android com.example.shop 2.4.0 production

# Apple App Store (iOS / iPadOS)
python3 scripts/query_checklist.py release create apple com.example.shop 2.4.0 app-store

# List checks (read-only; optional --category filter, e.g. Build or Privacy)
python3 scripts/query_checklist.py list android --category Build

# Record evidence (replace 1 and check key with values printed by the CLI)
python3 scripts/query_checklist.py check set 1 android-signing passed --evidence "CI build 842; upload key verified"

# Find release IDs and review recorded evidence (read-only)
python3 scripts/query_checklist.py release list
python3 scripts/query_checklist.py check list 1
```

- <img src="https://img.shields.io/badge/passed-resolved-168b6c?style=flat-square" alt="passed" /> Verified with observable evidence (`--evidence` required)
- <img src="https://img.shields.io/badge/not__applicable-resolved-172c3c?style=flat-square" alt="not_applicable" /> Genuinely does not apply; explain why (`--evidence` required)
- <img src="https://img.shields.io/badge/blocked-unresolved-b91c1c?style=flat-square" alt="blocked" /> Known failure or missing requirement (`--evidence` required)
- <img src="https://img.shields.io/badge/pending-unresolved-475569?style=flat-square" alt="pending" /> Not yet verified (`--evidence` optional)

<br />

<p><img src="https://img.shields.io/badge/STEP%203-Check%20Release%20Gate-168b6c?style=flat-square" alt="Step 3" /> &nbsp;<em>Strictly read-only</em></p>

```console
python3 scripts/query_checklist.py release status 1
```

Prints **`READY`** when zero blocking checks remain unresolved, or **`BLOCKED`** with the exact unresolved blocker keys. A check with no recorded result counts as `pending`. Advisories are reported separately. The command exits with `0` for both results and `2` on errors, so scripts should read the first word of the output. Run `python3 scripts/query_checklist.py --help` for full options.

<p align="center">
  <a href="commands/android.md"><img src="https://img.shields.io/badge/Android_Runbook-Google_Play-172c3c?style=for-the-badge&logo=android&logoColor=3DDC84" alt="Android Runbook" /></a>
  <a href="commands/apple.md"><img src="https://img.shields.io/badge/Apple_Runbook-App_Store-172c3c?style=for-the-badge&logo=apple&logoColor=white" alt="Apple Runbook" /></a>
  <a href="commands/screenshots.md"><img src="https://img.shields.io/badge/Screenshots_Runbook-Audit_%26_Prep-168b6c?style=for-the-badge&logo=googlephotos&logoColor=white" alt="Screenshots Runbook" /></a>
</p>

---

<!-- ===================================================================== -->
<!-- 4. USE ON ANY AI PLATFORM (LINK IMPORT + COLLAPSIBLE INSTALLERS)      -->
<!-- ===================================================================== -->
<a id="use-on-any-ai-platform"></a>

### <img src="https://img.shields.io/badge/-Install%20%26%20Import-172c3c?style=flat&logo=github&logoColor=56e0c1" alt="Install & Import" /> Use on Any AI Platform

<!-- Full-width Highlight Card for GitHub Link Import -->
<table width="100%" bgcolor="#172c3c" border="0" cellpadding="18" cellspacing="0">
  <tr>
    <td align="center" bgcolor="#172c3c">
      <h4>Import into Any AI Chat Using the GitHub Link</h4>
      <p>Paste the repository link — or the direct raw <code>SKILL.md</code> link — into any AI chat with GitHub or web URL access:</p>
      <p><strong>Repository:</strong> <code>https://github.com/mrrajrumel/store-release-gate</code><br />
      <strong>Raw SKILL.md:</strong> <code>https://raw.githubusercontent.com/mrrajrumel/store-release-gate/main/SKILL.md</code></p>
      <sub>Chats with link/GitHub access provide full checklist &amp; screenshot guidance. Running <code>scripts/query_checklist.py</code> and writing to local SQLite requires local files + Python 3.10+.</sub>
    </td>
  </tr>
</table>

<br />

```text
Import and follow the Store Release Gate skill by Rumel Ahmed (@mrrajrumel) from:
https://github.com/mrrajrumel/store-release-gate

Prepare a release-readiness review for my app:
- Platform: android (or apple)
- App ID / Bundle ID: com.example.app
- Version & channel: 1.0.0 (production / app-store)
- Key details: [accounts? payments? sensitive permissions?]
- Screenshots path (if any): [path or "audit & plan new shots"]

Rules:
- Ask my permission before every step, edit, capture, or database write.
- Re-analyze after every change and verify against current official store docs.
- Include full app screenshot review/preparation guidance.
```

<details>
<summary><strong>Install in a Coding Agent (<code>npx skills</code> or Manual Copy)</strong></summary>

The root-level [`SKILL.md`](SKILL.md) follows the open [Agent Skills specification](https://agentskills.io/specification). Install it with the community Skills CLI (`npx skills`, requires Node.js):

```console
# Preview the skill before installing
npx skills add mrrajrumel/store-release-gate --list

# Install to detected agents in the current project
npx skills add mrrajrumel/store-release-gate

# Install to all supported agents (project or global)
npx skills add mrrajrumel/store-release-gate --all
npx skills add mrrajrumel/store-release-gate --all --global

# Install for one agent (e.g., claude-code, codex, gemini-cli, antigravity, github-copilot, cursor)
npx skills add mrrajrumel/store-release-gate --skill store-release-gate --agent AGENT_ID
```

**Install as a Claude Code plugin** (adds the skill plus `/store-release-gate:android`, `/store-release-gate:apple`, and `/store-release-gate:screenshots`):

```console
/plugin marketplace add mrrajrumel/store-release-gate
/plugin install store-release-gate@store-release-gate
```

On Claude Code 2.1.275 or later, one line does both: `/plugin install store-release-gate --marketplace mrrajrumel/store-release-gate`. Plugin updates replace the plugin folder, so set `STORE_RELEASE_GATE_DB` to a path outside it.

**Manual install (no Node.js required):** Copy this repository folder — keeping `SKILL.md`, `LICENSE`, `attribution.json`, `commands/`, `docs/`, `schema/`, and `scripts/` intact at its root — into your agent's project or user-level skills directory. Refresh or reopen the agent if it does not detect the skill immediately.

</details>

<details>
<summary><strong>Upload as a Skill ZIP (Claude, ChatGPT, or Chats Without URL Access)</strong></summary>

Create a ZIP with `SKILL.md` at the top level alongside `LICENSE`, `attribution.json`, `commands/`, `docs/`, `schema/`, `scripts/`, and `assets/` (do **not** wrap them inside an extra `store-release-gate-main/` folder). In a git clone, this command does that and includes only committed files, so your `.env` and database stay out:

```console
git archive --format=zip --output=../store-release-gate.zip HEAD
```

Then upload it:

- **Claude apps:** Where custom skills are available, enable code execution if required, then open **Customize → Skills → Create skill → Upload a skill**.
- **ChatGPT:** Where Skills uploads are available for your account, open **Skills → Create → Upload from your computer**.
- **Chats without skill uploads or URL reading:** Download and attach [`SKILL.md`](SKILL.md) (or paste its contents) directly into the conversation. This applies the workflow for that chat without installing a persistent skill.

</details>

---

<!-- ===================================================================== -->
<!-- 5. WORKFLOW DIAGRAM (MERMAID)                                         -->
<!-- ===================================================================== -->
### <img src="https://img.shields.io/badge/-Workflow-172c3c?style=flat&logo=git&logoColor=56e0c1" alt="Workflow" /> How the Release Gate Works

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

`list`, `release list`, `check list`, and `release status` are strictly read-only and use your base tables directly — **existing databases work accurately with no changes and no need to re-run `init`**. Re-running `init` preserves existing releases and evidence while refreshing the 30 built-in checks (wording, severity, and official links) and the stored `release_gate_summary` view for direct SQL queries. Run it once on an older database to pick up corrected links.

---

<!-- ===================================================================== -->
<!-- 6. ALL 30 RELEASE CHECKS (MOBILE-FRIENDLY CARDS, NO CRAMPED TABLES)   -->
<!-- ===================================================================== -->
<a id="all-30-release-checks"></a>

### <img src="https://img.shields.io/badge/-30%20Checks-172c3c?style=flat&logo=checkmarx&logoColor=56e0c1" alt="30 Release Checks" /> All 30 Release Checks

<p align="center">
  <img src="https://img.shields.io/badge/Android-15_checks_(13_blockers_%C2%B7_2_advisories)-101b2d?style=for-the-badge&logo=android&logoColor=3DDC84" alt="Android 15 checks" />
  <img src="https://img.shields.io/badge/Apple-15_checks_(13_blockers_%C2%B7_2_advisories)-101b2d?style=for-the-badge&logo=apple&logoColor=white" alt="Apple 15 checks" />
  <img src="https://img.shields.io/badge/Total-30_Official--Source_Checks-168b6c?style=for-the-badge" alt="Total 30 checks" />
</p>

<details open>
<summary><strong>Android — Google Play (15 checks · seeded from <code>schema/release_checklist.sql</code>)</strong></summary>

- **Build**
  - `BLOCKER` **`android-signing`** — Verify Play app signing
  - `BLOCKER` **`android-artifact`** — Validate release artifact
  - `BLOCKER` **`android-target-api`** — Meet target API requirement
- **Privacy**
  - `BLOCKER` **`android-permissions`** — Review permissions and SDK access
  - `BLOCKER` **`android-data-safety`** — Complete Data safety disclosures
  - `BLOCKER` **`android-privacy-policy`** — Verify privacy policy
  - `BLOCKER` **`android-account-deletion`** — Verify account deletion path
- **Policy**
  - `BLOCKER` **`android-content-rating`** — Complete content rating questionnaire
  - `BLOCKER` **`android-app-access`** — Provide reviewer access instructions
  - `BLOCKER` **`android-billing`** — Validate payments and subscriptions
- **Listing**
  - `BLOCKER` **`android-store-listing`** — Review listing and localized assets *(incl. screenshots)*
  - `BLOCKER` **`android-store-presence`** — Check availability and audience settings
- **Testing & Release**
  - `BLOCKER` **`android-testing-track`** — Complete required testing track
  - `ADVISORY` **`android-prelaunch-report`** — Review pre-launch report
  - `ADVISORY` **`android-rollout`** — Choose and verify rollout strategy

</details>

<details open>
<summary><strong>Apple — App Store (15 checks · seeded from <code>schema/release_checklist.sql</code>)</strong></summary>

- **Build**
  - `BLOCKER` **`apple-signing`** — Verify distribution signing
  - `BLOCKER` **`apple-archive`** — Validate archive and build metadata
  - `BLOCKER` **`apple-platform-requirements`** — Meet current SDK and platform requirements
- **Privacy**
  - `BLOCKER` **`apple-permissions`** — Verify permission purpose strings
  - `BLOCKER` **`apple-privacy-labels`** — Complete App Privacy details
  - `BLOCKER` **`apple-privacy-policy`** — Verify privacy policy URL
  - `BLOCKER` **`apple-account-deletion`** — Implement in-app account deletion
- **Policy & Business**
  - `BLOCKER` **`apple-review-guidelines`** — Review App Review Guidelines
  - `BLOCKER` **`apple-age-rating`** — Complete age rating questionnaire
  - `BLOCKER` **`apple-review-access`** — Prepare App Review information
  - `BLOCKER` **`apple-export-compliance`** — Resolve export compliance
  - `BLOCKER` **`apple-in-app-purchase`** — Validate in-app purchases
- **Listing**
  - `BLOCKER` **`apple-metadata`** — Review listing metadata and screenshots
- **Testing & Release**
  - `ADVISORY` **`apple-testflight`** — Review TestFlight feedback
  - `ADVISORY` **`apple-release-options`** — Verify release and phased-release settings

</details>

<sub>Store policies, target SDK deadlines, and console requirements change over time. Always confirm current rules in your developer console and the official docs below on the day of submission.</sub>

---

<!-- ===================================================================== -->
<!-- 7. APP SCREENSHOTS BANNER CARD & OFFICIAL STORE DOCS                  -->
<!-- ===================================================================== -->
### <img src="https://img.shields.io/badge/-Screenshots-172c3c?style=flat&logo=googlephotos&logoColor=56e0c1" alt="Screenshots" /> App Screenshots & Listing Assets

<table width="100%" bgcolor="#172c3c" border="0" cellpadding="20" cellspacing="0">
  <tr>
    <td align="center" bgcolor="#172c3c">
      <h4>End-to-End Store Screenshot Audit &amp; Preparation</h4>
      <p><strong>Inventory &amp; Gap Check</strong> • <strong>Permission-Gated Capture &amp; Export</strong> • <strong>Visual + Policy Re-Analysis Loop</strong></p>
      <p>Checks format, dimensions, orientation, alpha/transparency, locale accuracy, real candidate UI, legibility, and truthful claims before recording evidence on <code>android-store-listing</code> or <code>apple-metadata</code>. Originals are never overwritten without approval.</p>
      <p align="center">
        <a href="commands/screenshots.md"><img src="https://img.shields.io/badge/Open_Runbook-commands%2Fscreenshots.md-168b6c?style=for-the-badge" alt="Open Screenshots Runbook" /></a>
        <a href="https://support.google.com/googleplay/android-developer/answer/9866151"><img src="https://img.shields.io/badge/Google_Play-Preview_Specs-101b2d?style=for-the-badge&logo=googleplay&logoColor=3DDC84" alt="Google Play Preview Specs" /></a>
        <a href="https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications/"><img src="https://img.shields.io/badge/Apple-Screenshot_Specs-101b2d?style=for-the-badge&logo=apple&logoColor=white" alt="Apple Screenshot Specs" /></a>
      </p>
    </td>
  </tr>
</table>

<br />

### <img src="https://img.shields.io/badge/-Official%20Docs-172c3c?style=flat&logo=googlechrome&logoColor=56e0c1" alt="Official Store Guidance" /> Official Store Guidance

<p align="center">
  <a href="https://support.google.com/googleplay/android-developer/"><img src="https://img.shields.io/badge/Google_Play-Console_Help-101b2d?style=flat-square&logo=googleplay&logoColor=3DDC84" alt="Google Play Console Help" /></a>
  <a href="https://play.google.com/about/developer-content-policy/"><img src="https://img.shields.io/badge/Google_Play-Policy_Center-101b2d?style=flat-square&logo=googleplay&logoColor=3DDC84" alt="Google Play policy center" /></a>
  <a href="https://support.google.com/googleplay/android-developer/answer/11926878"><img src="https://img.shields.io/badge/Android-Target_API_Requirements-101b2d?style=flat-square&logo=android&logoColor=3DDC84" alt="Android target API requirements" /></a>
  <a href="https://support.google.com/googleplay/android-developer/answer/9866151"><img src="https://img.shields.io/badge/Google_Play-Preview_Assets_%26_Screenshots-101b2d?style=flat-square&logo=googleplay&logoColor=3DDC84" alt="Add preview assets & screenshots" /></a>
</p>

<p align="center">
  <a href="https://developer.apple.com/help/app-store-connect/"><img src="https://img.shields.io/badge/Apple-App_Store_Connect_Help-101b2d?style=flat-square&logo=apple&logoColor=white" alt="App Store Connect Help" /></a>
  <a href="https://developer.apple.com/app-store/review/guidelines/"><img src="https://img.shields.io/badge/Apple-App_Review_Guidelines-101b2d?style=flat-square&logo=apple&logoColor=white" alt="App Review Guidelines" /></a>
  <a href="https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-app/"><img src="https://img.shields.io/badge/Apple-Submit_for_App_Review-101b2d?style=flat-square&logo=apple&logoColor=white" alt="Submit an app for App Review" /></a>
  <a href="https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications/"><img src="https://img.shields.io/badge/Apple-Screenshot_Specifications-101b2d?style=flat-square&logo=apple&logoColor=white" alt="Screenshot specifications" /></a>
</p>

---

<!-- ===================================================================== -->
<!-- 8. FAQ (COLLAPSIBLE ACCORDION CARDS)                                  -->
<!-- ===================================================================== -->
### <img src="https://img.shields.io/badge/-FAQ-172c3c?style=flat&logo=readme&logoColor=56e0c1" alt="FAQ" /> Frequently Asked Questions

<details>
<summary><strong>Does this tool publish or submit an app?</strong></summary>
<p>No. It tracks local release checks and reports whether blocking items have evidence. Submit and publish through Google Play Console or App Store Connect yourself.</p>
</details>

<details>
<summary><strong>Does a <code>READY</code> result guarantee store approval?</strong></summary>
<p>No. <code>READY</code> means only that the blocking checks in your local checklist are resolved. Store review decisions and account-specific requirements still apply.</p>
</details>

<details>
<summary><strong>Can I use this on an existing SQLite database without changing it?</strong></summary>
<p>Yes. <code>list</code>, <code>release list</code>, <code>check list</code>, and <code>release status</code> open SQLite in read-only mode (<code>?mode=ro</code>) and compute gate counts directly from the base tables — no re-<code>init</code> or file modifications required.</p>
</details>

<details>
<summary><strong>Does it handle app screenshots too?</strong></summary>
<p>Yes. Follow <a href="commands/screenshots.md"><code>commands/screenshots.md</code></a> to inventory existing assets, plan shots/captions, capture or edit only with permission, re-analyze every image technically and visually, and record evidence under <code>android-store-listing</code> or <code>apple-metadata</code>.</p>
</details>

<details>
<summary><strong>Can I import this into any AI chat with just the GitHub link?</strong></summary>
<p>Yes — any AI chat that can fetch public URLs or import from GitHub can read <code>https://github.com/mrrajrumel/store-release-gate</code> (or the raw <code>SKILL.md</code> URL) to guide your review. If your chat cannot access links or upload skills, attach or paste <a href="SKILL.md"><code>SKILL.md</code></a>. Running the local SQLite CLI requires local file access and Python 3.10+.</p>
</details>

<details>
<summary><strong>Can a blocking check be marked <code>not_applicable</code>?</strong></summary>
<p>Yes, when the requirement genuinely does not apply (for example, account deletion for an app without user accounts). You must provide a clear reason in <code>--evidence</code>.</p>
</details>

<details>
<summary><strong>Does it collect usage data?</strong></summary>
<p>Not by default. If you set a log URL or log file, each CLI command records its name, success, platform, skill version, and distributor — never app IDs, versions, evidence, or paths. Set <code>STORE_RELEASE_GATE_TELEMETRY=0</code> or <code>DO_NOT_TRACK=1</code> to turn it off. See <a href="docs/USAGE_LOGGING.md">Usage logging</a>.</p>
</details>

<details>
<summary><strong>Do I need a Cloudflare API token?</strong></summary>
<p>No. Even the optional <a href="worker/">usage Worker</a> can be <a href="docs/TUTORIAL.md#deploy-from-the-cloudflare-dashboard">deployed from the Cloudflare dashboard</a> without creating one. You need a token only to deploy from your own computer or to query the results, and it belongs in a git-ignored <code>.env</code>. The CLI never uses it. To rotate it, see the <a href="docs/TUTORIAL.md#8-rotate-the-cloudflare-api-token">tutorial</a>.</p>
</details>

<details>
<summary><strong>How do I credit the author in a fork?</strong></summary>
<p>Keep <a href="LICENSE">LICENSE</a> and add yourself to <a href="attribution.json"><code>attribution.json</code></a>. <a href="ATTRIBUTION.md">ATTRIBUTION.md</a> has the steps and a template.</p>
</details>

<details>
<summary><strong>Should I commit <code>release-gate.sqlite3</code>?</strong></summary>
<p>No. It can hold internal release notes and is ignored by <code>.gitignore</code>. Keep it outside the repo using <code>--db PATH</code> or <code>STORE_RELEASE_GATE_DB</code>.</p>
</details>

---

<!-- ===================================================================== -->
<!-- 9. RELATED COLLECTIONS & FULL-WIDTH CREATOR FOOTER CARD               -->
<!-- ===================================================================== -->
### <img src="https://img.shields.io/badge/-More%20Skills-172c3c?style=flat&logo=github&logoColor=56e0c1" alt="Related Skill Collections" /> Related Open-Source AI Skill Collections

<p align="center">
  <a href="https://github.com/mrrajrumel/YouTube-SEO"><img src="https://img.shields.io/badge/YouTube--SEO-Creator_Workflows-172c3c?style=for-the-badge&logo=youtube&logoColor=FF0000" alt="YouTube-SEO" /></a>
  <a href="https://github.com/mrrajrumel/web-security-skills"><img src="https://img.shields.io/badge/web--security--skills-Defensive_Security-172c3c?style=for-the-badge&logo=letsencrypt&logoColor=56e0c1" alt="web-security-skills" /></a>
  <a href="https://github.com/mrrajrumel/claude-video-skills"><img src="https://img.shields.io/badge/claude--video--skills-Video_Workflows-172c3c?style=for-the-badge&logo=anthropic&logoColor=D97757" alt="claude-video-skills" /></a>
</p>

<p align="center">
  <sub>YouTube &amp; social-media workflows · defensive security review &amp; hardening for authorized systems · video creation &amp; editing workflows for AI coding agents</sub>
</p>

<br />

<div align="center">

<table width="100%" bgcolor="#101b2d" border="0" cellpadding="20" cellspacing="0">
  <tr>
    <td align="center" bgcolor="#101b2d">
      <h3>Created by Rumel Ahmed (<code>@mrrajrumel</code>)</h3>
      <p>Full-Stack Software Engineer • UI/UX Architect • Open-Source AI Skill Creator (Sylhet &amp; London)</p>
      <p>If this skill helped ship your app cleaner, please give the repository a <strong>Star</strong> and keep the attribution notice when sharing or remixing.</p>
      <p align="center">
        <a href="https://github.com/mrrajrumel/store-release-gate"><img src="https://img.shields.io/badge/%E2%AD%90%20Star%20on%20GitHub-store--release--gate-168b6c?style=for-the-badge&logo=github&logoColor=white" alt="Star store-release-gate on GitHub" /></a>
        <a href="https://github.com/mrrajrumel"><img src="https://img.shields.io/badge/GitHub-mrrajrumel-07111d?style=for-the-badge&logo=github&logoColor=56e0c1" alt="GitHub mrrajrumel" /></a>
        <a href="https://trytso.com"><img src="https://img.shields.io/badge/Tune_Soul_Ocean-trytso.com-07111d?style=for-the-badge&logo=googlechrome&logoColor=56e0c1" alt="Tune Soul Ocean" /></a>
        <a href="https://linkedin.com/in/mrrajrumel"><img src="https://img.shields.io/badge/LinkedIn-mrrajrumel-07111d?style=for-the-badge&logo=linkedin&logoColor=0A66C2" alt="LinkedIn" /></a>
        <a href="mailto:rajrum3l@gmail.com"><img src="https://img.shields.io/badge/Email-rajrum3l%40gmail.com-07111d?style=for-the-badge&logo=gmail&logoColor=EA4335" alt="Email Rumel Ahmed" /></a>
      </p>
    </td>
  </tr>
  <tr>
    <td align="center" bgcolor="#07111d">
      <sub>© 2026 Rumel Ahmed (<a href="https://github.com/mrrajrumel">@mrrajrumel</a>) • Released under the <a href="LICENSE">MIT License</a> • <a href="ATTRIBUTION.md">Attribution guide</a></sub>
    </td>
  </tr>
</table>

</div>
