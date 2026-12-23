# Usage Worker

An optional Cloudflare Worker that receives usage events from the Store Release Gate CLI. **Only a maintainer who wants usage numbers needs it.** End users never deploy it and never need a Cloudflare token.

- `src/index.js`: validates each event against a fixed schema and writes it to Workers Analytics Engine
- `wrangler.jsonc`: the Analytics Engine and rate-limit bindings, with no account ID or secrets
- `test/index.test.js`: tests that need only Node.js 22 or later

```console
npm test
npm run check
npm run dev
npm run deploy
```

`check` builds without uploading. `deploy` reads `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` from the git-ignored `../.env`.

You can also deploy from the Cloudflare dashboard without creating an API token. From the repository root, the deploy command is `npx wrangler@4 deploy --config worker/wrangler.jsonc`.

Full steps, including the ingest key, queries, and token rotation: [tutorial](../docs/TUTORIAL.md#7-deploy-the-usage-worker-maintainers-only). Event format and privacy: [usage logging](../docs/USAGE_LOGGING.md).

Created by Rumel Ahmed ([@mrrajrumel](https://github.com/mrrajrumel)) under the [MIT License](../LICENSE).
