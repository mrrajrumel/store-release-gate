# Step-by-step tutorial

Steps 1 to 6 are for everyone. Steps 7 and 8 are only for a maintainer who runs the optional usage Worker.

- [1. Set up](#1-set-up)
- [2. Configure .env](#2-configure-env)
- [3. Run the tests](#3-run-the-tests)
- [4. Track your first release](#4-track-your-first-release)
- [5. Use it as a skill or plugin](#5-use-it-as-a-skill-or-plugin)
- [6. Choose whether to log usage](#6-choose-whether-to-log-usage)
- [7. Deploy the usage Worker (maintainers only)](#7-deploy-the-usage-worker-maintainers-only)
- [8. Rotate the Cloudflare API token](#8-rotate-the-cloudflare-api-token)
- [Troubleshooting](#troubleshooting)

Commands are for macOS and Linux. On Windows PowerShell, use `python` in place of `python3` where needed; other differences are shown.

## 1. Set up

You need Git and Python 3.10 or later. There are no Python packages to install.

```bash
git clone https://github.com/mrrajrumel/store-release-gate.git
```

```bash
cd store-release-gate
```

```bash
python3 scripts/query_checklist.py --version
```

The first line should be `store-release-gate 1.1.0`, followed by the author and license.

## 2. Configure .env

This step is optional: every setting has a default.

macOS and Linux:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Limit who can read it (macOS and Linux):

```bash
chmod 600 .env
```

Open `.env` in an editor. To keep the database outside the repository, set for example:

```dotenv
STORE_RELEASE_GATE_DB=~/release-gate/release-gate.sqlite3
```

Confirm that git ignores the file. This must print a line that names `.gitignore` and `.env`:

```bash
git check-ignore -v .env
```

Rules for `.env`:

- One `NAME=value` per line. Quotes and `# comments` are supported.
- Variables already set in your shell win over `.env`.
- Real values go only in `.env`, never in `.env.example`.

## 3. Run the tests

```bash
python3 -m unittest discover -s tests -v
```

The output must end with `OK`. The tests use temporary databases and a local test server; they never read your `.env` or contact the internet.

If you have Node.js 22 or later, test the Worker too:

```bash
npm --prefix worker test
```

If you have Claude Code, validate the plugin:

```bash
claude plugin validate . --strict
```

## 4. Track your first release

Create the database:

```bash
python3 scripts/query_checklist.py init
```

Create a release. Use your real app ID, version, and channel:

```bash
python3 scripts/query_checklist.py release create android com.example.shop 2.4.0 production
```

For Apple:

```bash
python3 scripts/query_checklist.py release create apple com.example.shop 2.4.0 app-store
```

Each command prints a release ID. The rest of this step uses ID `1`. To see all IDs later:

```bash
python3 scripts/query_checklist.py release list
```

Read the checks:

```bash
python3 scripts/query_checklist.py list android
```

Record a result with evidence:

```bash
python3 scripts/query_checklist.py check set 1 android-signing passed --evidence "CI build 842; upload key verified"
```

If a check does not apply, say why:

```bash
python3 scripts/query_checklist.py check set 1 android-account-deletion not_applicable --evidence "App has no user accounts"
```

Review what you recorded:

```bash
python3 scripts/query_checklist.py check list 1
```

Check the gate:

```bash
python3 scripts/query_checklist.py release status 1
```

It prints `BLOCKED` with the unresolved keys until every blocking check is `passed` or `not_applicable`, then `READY`. `READY` does not guarantee store approval.

## 5. Use it as a skill or plugin

### Claude Code plugin

Run these inside Claude Code:

```text
/plugin marketplace add mrrajrumel/store-release-gate
/plugin install store-release-gate@store-release-gate
```

Then start with a runbook:

```text
/store-release-gate:android
/store-release-gate:apple
/store-release-gate:screenshots
```

Or ask in your own words: "Use store-release-gate to check my Android release."

A plugin update replaces the plugin folder, including a database or `.env` inside it. Keep both elsewhere by setting these in your shell profile:

```bash
export STORE_RELEASE_GATE_DB="$HOME/release-gate/release-gate.sqlite3"
export STORE_RELEASE_GATE_ENV_FILE="$HOME/release-gate/.env"
```

To try local changes without installing:

```bash
claude --plugin-dir .
```

### Other coding agents (Codex, Gemini CLI, Cursor, GitHub Copilot, and more)

With Node.js, list the skill first, then install it:

```bash
npx skills add mrrajrumel/store-release-gate --list
```

```bash
npx skills add mrrajrumel/store-release-gate
```

Without Node.js, copy the whole folder into your agent's skills directory and keep the name `store-release-gate`.

### Apps that accept a skill ZIP

```bash
git archive --format=zip --output=../store-release-gate.zip HEAD
```

This includes committed files only, so `.env` and databases stay out. Upload the ZIP in the app's skill settings.

### Any other AI chat

Paste the repository link, or attach `SKILL.md`. The chat can guide you through the checks but cannot run the local CLI.

## 6. Choose whether to log usage

Logging is off until you turn it on. Check the state at any time; this sends nothing:

```bash
python3 scripts/usage_log.py status
```

To keep a local log only, set this in `.env`:

```dotenv
STORE_RELEASE_GATE_LOG_FILE=usage-log.jsonl
```

To send events to a Worker you trust, set its URL:

```dotenv
STORE_RELEASE_GATE_LOG_URL=https://store-release-gate.YOUR-SUBDOMAIN.workers.dev/v1/events
```

Then send a test event:

```bash
python3 scripts/usage_log.py test
```

Each configured destination should report `ok`. To opt out of everything, set:

```dotenv
STORE_RELEASE_GATE_TELEMETRY=0
```

The exact fields, privacy notes, and failure behavior are in [Usage logging](USAGE_LOGGING.md).

## 7. Deploy the usage Worker (maintainers only)

Choose one way to deploy. Both create the same Worker, named `store-release-gate`:

- **From the Cloudflare dashboard:** no local tools, and no API token to create. Cloudflare redeploys when `main` changes.
- **From your computer:** you control each deployment, using an API token kept in `.env`.

### Deploy from the Cloudflare dashboard

You need a Cloudflare account and access to the GitHub repository, or to your own fork.

1. Open [Workers & Pages](https://dash.cloudflare.com/?to=/:account/workers-and-pages) and select **Create application → GitHub**.
2. Allow access to the repository, then select it.
3. Use these settings:

   | Setting | Value |
   | --- | --- |
   | Worker name | `store-release-gate` |
   | Production branch | `main` |
   | Root directory | empty or `/` |
   | Build command | empty |
   | Deploy command | the command below |

   ```bash
   npx wrangler@4 deploy --config worker/wrangler.jsonc
   ```

4. Select **Save and Deploy**. The build log should list `env.USAGE` and `env.RATE_LIMITER`, then print the Worker URL.
5. Open the Worker URL with `/health` at the end. It should show `{"message":"ok"}`.
6. Optional: to require an ingest key, open the Worker's **Settings → Variables and Secrets** and add a secret named `INGEST_KEY` with a long random value. Give the same value to your users as `STORE_RELEASE_GATE_LOG_KEY`.
7. Set `STORE_RELEASE_GATE_LOG_URL` in `.env` to the Worker URL plus `/v1/events`, and run `python3 scripts/usage_log.py test`.

If the build says `Could not detect a directory containing static files`, the deploy command is missing `--config worker/wrangler.jsonc`. If the Worker answers `Hello world`, the build has not deployed yet: check its log under **Settings → Builds**.

The query in the last step below, and [token rotation](#8-rotate-the-cloudflare-api-token), apply only if you also create an API token. To query the results, it needs only **Account → Account Analytics → Read**.

### Deploy from your computer

You need a Cloudflare account and Node.js 22 or later. The API token stays on your machine.

1. In the Cloudflare dashboard, open **My Profile → API Tokens → Create Token → Create Custom Token**. Limit it to your one account, set an expiry date, and grant only:
   - **Account → Workers Scripts → Edit** (deploy)
   - **Account → Account Analytics → Read** (query the results)
2. Put the token and your account ID in `.env`, after `CLOUDFLARE_API_TOKEN=` and `CLOUDFLARE_ACCOUNT_ID=`. Use an editor rather than a shell command, so that the token does not end up in your shell history.
3. If your account has never used Workers or Analytics Engine, open **Workers & Pages** in the dashboard once to choose a `workers.dev` subdomain, and enable Analytics Engine if prompted.
4. Go to the Worker folder:

   ```bash
   cd worker
   ```

5. Run its tests, then build without uploading:

   ```bash
   npm test
   ```

   ```bash
   npm run check
   ```

6. Try it locally. This needs no token. Leave it running:

   ```bash
   npm run dev
   ```

   In a second terminal, from the repository root:

   ```bash
   STORE_RELEASE_GATE_LOG_URL=http://localhost:8787/v1/events python3 scripts/usage_log.py test
   ```

   It should print `endpoint: ok`. Stop the first terminal with Ctrl+C.
7. Deploy:

   ```bash
   npm run deploy
   ```

   Wrangler prints the Worker URL.
8. Optional: require an ingest key. Wrangler asks for the value; make up a long random one. Give the same value to your users as `STORE_RELEASE_GATE_LOG_KEY`.

   ```bash
   npx wrangler@4 secret put INGEST_KEY --env-file ../.env
   ```

9. Return to the repository root, set `STORE_RELEASE_GATE_LOG_URL` in `.env` to the Worker URL plus `/v1/events`, and run `python3 scripts/usage_log.py test`.
10. Query the last 30 days from the repository root. New events can take a few minutes to appear.

    ```bash
    (set -a; . ./.env; set +a; curl -sS "https://api.cloudflare.com/client/v4/accounts/$CLOUDFLARE_ACCOUNT_ID/analytics_engine/sql" -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" --data "SELECT blob1 AS event, blob4 AS distributor, SUM(_sample_interval) AS total FROM store_release_gate_usage WHERE timestamp > NOW() - INTERVAL '30' DAY GROUP BY event, distributor ORDER BY total DESC")
    ```

Stored columns: `blob1` event, `blob2` platform (`none` if not given), `blob3` skill version, `blob4` distributor, `blob5` `ok` or `error`.

## 8. Rotate the Cloudflare API token

Rotation changes only `.env`. No code change, commit, or redeploy is needed, because the deployed Worker does not use the token.

1. Create a new token with the same two permissions as in step 7.
2. Replace the value after `CLOUDFLARE_API_TOKEN=` in `.env` and save.
3. If the variable is also set in your shell, clear it, because a shell value can win over `.env`:

   ```bash
   unset CLOUDFLARE_API_TOKEN
   ```

4. Check the new token from the `worker` folder. This lists the Worker's secrets by name, never by value:

   ```bash
   npx wrangler@4 secret list --env-file ../.env
   ```

5. Only after that works, delete the old token in the Cloudflare dashboard.
6. Confirm that git still sees nothing:

   ```bash
   git status --short
   ```

**If a token was exposed**, delete it in the dashboard first and create the new one afterwards. Removing it from a file or from git history does not make it safe again.

To rotate the ingest key, run the `secret put INGEST_KEY` command from step 7 again and update `STORE_RELEASE_GATE_LOG_KEY`. Clients with the old key get `401` until they are updated; their checklist commands keep working.

## Troubleshooting

| Message or symptom | Fix |
| --- | --- |
| `Database not found` | Run `init`, or pass the `--db PATH` you used before |
| `is not an initialized checklist database` | The file exists but has no checklist. Check the path, or run `init` |
| `does not belong to release` | The key is for the other platform or misspelled. Run `list android` or `list apple` |
| `requires a non-empty --evidence note` | Add `--evidence "..."` for every status except `pending` |
| An old database shows outdated links | Run `init` once. Releases and evidence are kept |
| `nothing sent: ...` | Logging is off for the reason shown |
| `endpoint: failed: HTTP Error 401` | `STORE_RELEASE_GATE_LOG_KEY` does not match the Worker's `INGEST_KEY` |
| `endpoint: failed: HTTP Error 404` | The URL must end in `/v1/events` |
| Wrangler reports an authentication error | Check the token's permissions, expiry, and account ID in `.env` |
