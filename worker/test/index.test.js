import assert from "node:assert/strict";
import { test } from "node:test";
import worker from "../src/index.js";

const EVENT = {
  schema: 1, event: "release.status", ok: true, platform: "android",
  skill_version: "1.1.0", distributor: "mrrajrumel",
};

function setup(extra = {}) {
  const points = [];
  return { points, env: { USAGE: { writeDataPoint: (point) => points.push(point) }, ...extra } };
}

function post(body, headers = {}) {
  return new Request("https://worker.test/v1/events", {
    method: "POST",
    headers: { "Content-Type": "application/json", "CF-Connecting-IP": "203.0.113.7", ...headers },
    body: typeof body === "string" ? body : JSON.stringify(body),
  });
}

test("stores a valid event without the sender's address", async () => {
  const { env, points } = setup();
  assert.equal((await worker.fetch(post(EVENT), env)).status, 202);
  assert.deepEqual(points, [{
    indexes: ["release.status"],
    blobs: ["release.status", "android", "1.1.0", "mrrajrumel", "ok"],
    doubles: [1],
  }]);
  assert.equal((await worker.fetch(post({ ...EVENT, event: "init", platform: null }), env)).status, 202);
  assert.equal(points[1].blobs[1], "none");
});

test("rejects events outside the schema", async () => {
  const { distributor, ...missing } = EVENT;
  const bad = [
    { ...EVENT, app_id: "com.example.app" }, missing, { ...EVENT, event: "other" },
    { ...EVENT, ok: "yes" }, { ...EVENT, platform: "web" }, { ...EVENT, schema: 2 },
    { ...EVENT, distributor: "a b" }, { ...EVENT, skill_version: "1.1.0; x" }, [], null, 5, "{oops",
  ];
  const { env, points } = setup();
  for (const body of bad) {
    assert.equal((await worker.fetch(post(body), env)).status, 400, JSON.stringify(body));
  }
  assert.equal(points.length, 0);
});

test("limits size, content type, method and path", async () => {
  const { env, points } = setup();
  const status = async (request) => (await worker.fetch(request, env)).status;
  assert.equal(await status(post(" ".repeat(2000))), 413);
  assert.equal(await status(post(EVENT, { "Content-Type": "text/plain" })), 415);
  assert.equal(await status(new Request("https://worker.test/v1/events")), 405);
  assert.equal(await status(new Request("https://worker.test/other")), 404);
  assert.equal(await status(new Request("https://worker.test/health")), 200);
  assert.equal(points.length, 0);
});

test("requires the ingest key only when one is configured", async () => {
  const { env, points } = setup({ INGEST_KEY: "test-key" });
  assert.equal((await worker.fetch(post(EVENT), env)).status, 401);
  assert.equal((await worker.fetch(post(EVENT, { "X-Ingest-Key": "wrong" }), env)).status, 401);
  assert.equal((await worker.fetch(post(EVENT, { "X-Ingest-Key": "test-key" }), env)).status, 202);
  assert.equal(points.length, 1);
});

test("applies the rate limit by address", async () => {
  const keys = [];
  const { env, points } = setup({
    RATE_LIMITER: { limit: async ({ key }) => { keys.push(key); return { success: false }; } },
  });
  assert.equal((await worker.fetch(post(EVENT), env)).status, 429);
  assert.deepEqual(keys, ["203.0.113.7"]);
  assert.equal(points.length, 0);
});
