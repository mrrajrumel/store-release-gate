// Usage ingest for Store Release Gate, by Rumel Ahmed (@mrrajrumel). MIT License.
// Accepts one small, fixed-shape event and writes it to Workers Analytics Engine.
// It never stores IP addresses, headers, or any field outside the schema.

const MAX_BODY_BYTES = 1024;
const EVENTS = new Set([
  "init", "list", "release.create", "release.list", "release.status",
  "check.list", "check.set", "test",
]);
const PLATFORMS = new Set(["android", "apple", null]);
const FIELDS = ["schema", "event", "ok", "platform", "skill_version", "distributor"];

function reply(status, message, headers = {}) {
  return Response.json({ message }, { status, headers: { "Cache-Control": "no-store", ...headers } });
}

function isValid(event) {
  return event !== null && typeof event === "object" && !Array.isArray(event)
    && Object.keys(event).length === FIELDS.length
    && FIELDS.every((field) => Object.hasOwn(event, field))
    && event.schema === 1
    && EVENTS.has(event.event)
    && typeof event.ok === "boolean"
    && PLATFORMS.has(event.platform)
    && typeof event.skill_version === "string"
    && /^(\d{1,4}\.\d{1,4}\.\d{1,4}|unknown)$/.test(event.skill_version)
    && typeof event.distributor === "string"
    && /^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$/.test(event.distributor);
}

async function keyMatches(given, expected) {
  const digest = (text) => crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  const [a, b] = (await Promise.all([digest(given), digest(expected)])).map((d) => new Uint8Array(d));
  return a.reduce((difference, byte, i) => difference | (byte ^ b[i]), 0) === 0;
}

// Returns null as soon as the body passes the limit, without buffering the rest.
async function readLimited(request) {
  if (!request.body) return "";
  const decoder = new TextDecoder();
  let size = 0;
  let text = "";
  for await (const chunk of request.body) {
    size += chunk.byteLength;
    if (size > MAX_BODY_BYTES) return null;
    text += decoder.decode(chunk, { stream: true });
  }
  return text + decoder.decode();
}

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === "/health" && request.method === "GET") return reply(200, "ok");
    if (pathname !== "/v1/events") return reply(404, "not found");
    if (request.method !== "POST") return reply(405, "use POST", { Allow: "POST" });

    // The address is only the rate limiter's key; it is never logged or stored.
    if (env.RATE_LIMITER) {
      const key = request.headers.get("CF-Connecting-IP") ?? "unknown";
      const { success } = await env.RATE_LIMITER.limit({ key });
      if (!success) return reply(429, "too many requests", { "Retry-After": "60" });
    }
    if (env.INGEST_KEY && !(await keyMatches(request.headers.get("X-Ingest-Key") ?? "", env.INGEST_KEY))) {
      return reply(401, "missing or wrong ingest key");
    }
    const contentType = (request.headers.get("Content-Type") ?? "").split(";")[0].trim().toLowerCase();
    if (contentType !== "application/json") return reply(415, "use application/json");

    const text = await readLimited(request);
    if (text === null) return reply(413, "event is too large");
    let event;
    try {
      event = JSON.parse(text);
    } catch {
      return reply(400, "invalid JSON");
    }
    if (!isValid(event)) return reply(400, "event does not match schema 1");

    env.USAGE.writeDataPoint({
      indexes: [event.event],
      blobs: [event.event, event.platform ?? "none", event.skill_version, event.distributor, event.ok ? "ok" : "error"],
      doubles: [1],
    });
    return reply(202, "accepted");
  },
};
