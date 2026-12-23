# Usage logging

Usage logging is **off by default**. The repository ships without a log URL, so a fresh install sends nothing.

## How it works

```mermaid
flowchart LR
    A["query_checklist.py command"] --> B{"Logging configured and not opted out?"}
    B -- "No" --> C["Nothing recorded"]
    B -- "Yes" --> D["Local JSON Lines file"]
    B -- "Yes" --> E["Cloudflare Worker"]
    E --> F["Workers Analytics Engine"]
```

The CLI posts to a Worker that can only append validated events. No Cloudflare API token is ever sent to, or needed by, end users: the Worker writes through a binding inside the maintainer's account.

Logging lives in the Python CLI, so it behaves the same in every agent and on every operating system that runs it. A chat that only reads `SKILL.md` runs no code and logs nothing.

## What an event contains

```json
{"schema": 1, "event": "release.status", "ok": true, "platform": null, "skill_version": "1.1.0", "distributor": "mrrajrumel"}
```

| Field | Values |
| --- | --- |
| `schema` | Always `1` |
| `event` | `init`, `list`, `release.create`, `release.list`, `release.status`, `check.list`, `check.set`, or `test` |
| `ok` | `true` if the command succeeded. A `BLOCKED` gate is still a successful command |
| `platform` | `android` or `apple` when it is a command argument (`list`, `release create`), otherwise `null` |
| `skill_version` | `version` from `attribution.json` |
| `distributor` | `distribution.maintainer` from `attribution.json` |

The local file also gets a UTC `timestamp`; Analytics Engine adds its own. Events never contain app IDs, app versions, channels, release IDs, check keys, evidence, file paths, user names, or a machine identifier.

As with any web request, Cloudflare sees the sender's IP address. The Worker uses it only as the rate-limit key and does not store it. If you operate a Worker for other people, tell them so and follow the privacy rules that apply to you.

## Settings

Set these in the environment or in `.env` beside `SKILL.md`. The environment wins.

| Variable | Purpose |
| --- | --- |
| `STORE_RELEASE_GATE_LOG_URL` | Worker URL ending in `/v1/events`. Must be `https`, except for localhost |
| `STORE_RELEASE_GATE_LOG_FILE` | Local file that receives one JSON event per line. The folder must exist |
| `STORE_RELEASE_GATE_LOG_KEY` | Sent as `X-Ingest-Key`; needed only if the Worker has an `INGEST_KEY` secret |
| `STORE_RELEASE_GATE_TELEMETRY` | `0`, `false`, `no`, or `off` turns all logging off |
| `DO_NOT_TRACK` | Any value except empty, `0`, `false`, `no`, or `off` turns all logging off. Environment only |
| `STORE_RELEASE_GATE_ENV_FILE` | Path to a different `.env` file. Environment only. Useful for plugins, whose folder is replaced on update |

Only the `.env` beside `SKILL.md` (or the file named above) is read. A `.env` in your current project is ignored, so a project you review cannot redirect logging. The CLI keeps only `STORE_RELEASE_GATE_*` names and drops everything else in the file, including `CLOUDFLARE_API_TOKEN`.

## Check, test, and opt out

Show the current state without sending anything:

```console
python3 scripts/usage_log.py status
```

Send one `test` event and report the result of each destination:

```console
python3 scripts/usage_log.py test
```

Turn logging off for good by adding `STORE_RELEASE_GATE_TELEMETRY=0` to `.env`, or by clearing the URL and file settings. For one command:

```bash
STORE_RELEASE_GATE_TELEMETRY=0 python3 scripts/query_checklist.py list android
```

## Fallback when the Worker is unavailable

- Checklist commands finish their own work first, then log. A logging failure never changes their output or exit code.
- The network timeout is 2 seconds. There is no retry, queue, or later resend, so that event is lost.
- Redirects are refused, so events and the key go only to the host you configured.
- For a record that does not depend on the network, set `STORE_RELEASE_GATE_LOG_FILE`. It works alone or together with the URL.
- `usage_log.py test` is the way to see errors, because normal commands stay silent about them.

## Limits of this data

The endpoint is public by design. An ingest key given to many users is not a secret: it reduces noise but does not authenticate anyone. Someone can send false events, so use the numbers as a rough guide only.

## Worker responses

| Status | Meaning |
| --- | --- |
| `202` | Event accepted |
| `400` | Invalid JSON or an event outside the schema |
| `401` | `INGEST_KEY` is set on the Worker and the key is missing or wrong |
| `404` / `405` | Wrong path, or a method other than `POST` |
| `413` / `415` | Body over 1024 bytes, or not `application/json` |
| `429` | Rate limit reached (60 requests per minute per address by default) |

`GET /health` returns `200` and writes nothing. To deploy the Worker, see the [tutorial](TUTORIAL.md#7-deploy-the-usage-worker-maintainers-only).
