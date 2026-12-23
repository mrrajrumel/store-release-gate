# Attribution

Store Release Gate was created by **Rumel Ahmed ([@mrrajrumel](https://github.com/mrrajrumel))**.
Upstream: <https://github.com/mrrajrumel/store-release-gate>

## What is required and what is requested

- **Required by the [MIT License](LICENSE):** keep the copyright and permission notice in every copy or substantial portion.
- **Requested, not required:** keep the `upstream` block in `attribution.json`, the author headers in `scripts/`, and the credit in `SKILL.md`, and say clearly that your copy is a modified version.

## Where attribution lives

| File | Fields | Used by |
| --- | --- | --- |
| `LICENSE` | Copyright notice | The license itself |
| `attribution.json` | `version`, `upstream`, `distribution` | `query_checklist.py --version` and optional usage events |
| `SKILL.md` | `metadata.author`, `metadata.repository`, `metadata.version` | Agent Skills clients |
| `.claude-plugin/plugin.json` | `author`, `repository`, `version` | Claude Code plugin details |
| `.claude-plugin/marketplace.json` | `owner` | Claude Code marketplace details |
| `worker/package.json` | `author`, `version` | Worker maintainers |

## Behavior

Attribution is static text. `attribution.json` is read locally and nothing is fetched or checked online. The same file always gives the same output:

```console
python3 scripts/query_checklist.py --version
```

- If `distribution.repository` equals `upstream.repository`, the output shows the original author, repository, and license.
- If it differs, one more line names the fork's maintainer and repository.
- If the file is missing or invalid, the built-in upstream credit is shown with version `unknown`. The checklist keeps working.

Editing or removing attribution never disables a feature, and a fork is never reported automatically. If the person running a copy has turned on [usage logging](docs/USAGE_LOGGING.md), events carry `distribution.maintainer` so that activity can be grouped by distributor. That value is self-reported, so it is a hint and not proof of origin.

## Steps for a fork

1. Keep `LICENSE`. If you add your own copyright line, put it below the original one.
2. In `attribution.json`, leave `upstream` as it is and change only `distribution`:

   ```json
   "distribution": {
     "maintainer": "YOUR-HANDLE",
     "repository": "https://github.com/YOUR-HANDLE/YOUR-FORK"
   }
   ```

   `maintainer` may use letters, digits, `.`, `_`, and `-`, up to 64 characters. Anything else is logged as `unknown`.
3. In `.claude-plugin/marketplace.json`, set `owner` to yourself. In `plugin.json`, set `repository` and `homepage` to your fork and keep `author` as the original author.
4. If you run your own usage Worker, use your own URL and secrets. Never reuse someone else's.
5. Add this to your README and fill it in:

   ```markdown
   ## Credits

   Based on [Store Release Gate](https://github.com/mrrajrumel/store-release-gate)
   by Rumel Ahmed (@mrrajrumel), used under the MIT License.
   Modified by YOUR-NAME. Changes: SHORT-SUMMARY.
   ```

6. Check the result:

   ```console
   python3 scripts/query_checklist.py --version
   python3 -m unittest discover -s tests
   ```

## Releasing a new version

Change the version in `attribution.json`, `SKILL.md`, `.claude-plugin/plugin.json`, and `worker/package.json` together. The tests fail if they differ.
