// Zero-dependency stdio-to-Streamable-HTTP bridge for AskCrawl's hosted MCP server.
// Node.js 18+, ESM.

export const VERSION = "0.1.2";
export const DEFAULT_URL = "https://api.askcrawl.com/mcp";
export const DEMO_KEY = "ac_DEMO-public-samples-no-charge";
const BAD_KEY = /[\s\x00-\x1f\x7f]/;

/** Trim API key and fall back to DEMO_KEY when unset. Never echoes key on error. */
export function cleanKey(raw) {
  if (raw === undefined || raw === null) return DEMO_KEY;
  const key = String(raw).trim();
  if (!key) return DEMO_KEY;
  if (BAD_KEY.test(key)) {
    throw new Error("ASKCRAWL_API_KEY contains whitespace or control characters; remove them and try again.");
  }
  return key;
}

/** Extract JSON payload strings from an SSE (text/event-stream) body. */
export function parseSse(text) {
  const events = [];
  let dataLines = [];
  for (const rawLine of text.split(/\r?\n/)) {
    if (rawLine === "") {
      if (dataLines.length > 0) {
        const payload = dataLines.join("\n").trim();
        if (payload) events.push(payload);
        dataLines = [];
      }
      continue;
    }
    if (rawLine.startsWith("data:")) {
      dataLines.push(rawLine.slice(5).replace(/^ /, ""));
    }
  }
  if (dataLines.length > 0) {
    const payload = dataLines.join("\n").trim();
    if (payload) events.push(payload);
  }
  return events;
}

const errorReply = (id, message, code = -32000) =>
  JSON.stringify({ jsonrpc: "2.0", id: id ?? null, error: { code, message } });

export class Bridge {
  constructor({ apiKey, url = DEFAULT_URL, timeoutMs = 120_000, fetchImpl = fetch } = {}) {
    this.apiKey = cleanKey(apiKey);
    this.url = url;
    this.timeoutMs = timeoutMs;
    this.fetchImpl = fetchImpl;
    this.sessionId = null;
  }

  async forward(line) {
    const raw = line.trim();
    if (!raw) return [];
    let parsed;
    try {
      parsed = JSON.parse(raw);
    } catch (err) {
      return [errorReply(null, `Invalid JSON-RPC message: ${err.message}`, -32700)];
    }

    const isObj = parsed !== null && typeof parsed === "object" && !Array.isArray(parsed);
    const hasId = isObj && Object.prototype.hasOwnProperty.call(parsed, "id");
    const msgId = hasId ? parsed.id : null;

    const headers = {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      Authorization: `Bearer ${this.apiKey}`,
      "User-Agent": `askcrawl-mcp-node/${VERSION}`,
    };
    if (this.sessionId) headers["Mcp-Session-Id"] = this.sessionId;

    let res;
    let body;
    try {
      res = await this.fetchImpl(this.url, {
        method: "POST",
        headers,
        body: raw,
        signal: AbortSignal.timeout(this.timeoutMs),
      });
      const sid = res.headers.get("mcp-session-id");
      if (sid) this.sessionId = sid;
      body = (await res.text()).trim();
    } catch (err) {
      if (!hasId) return [];
      return [errorReply(msgId, `AskCrawl MCP connection error: ${err.message}`)];
    }

    if (!res.ok) {
      if (!hasId) return [];
      if (body) {
        try {
          const obj = JSON.parse(body);
          if (obj && typeof obj === "object" && "jsonrpc" in obj) return [JSON.stringify(obj)];
        } catch {
          // fall through to wrapped error
        }
      }
      return [errorReply(msgId, `AskCrawl MCP HTTP ${res.status}: ${body.slice(0, 300) || res.statusText}`)];
    }

    if (res.status === 202 || res.status === 204 || !body) return [];
    const contentType = (res.headers.get("content-type") || "").toLowerCase();
    if (contentType.includes("text/event-stream")) return parseSse(body);
    try {
      const decoded = JSON.parse(body);
      return Array.isArray(decoded) ? decoded.map((item) => JSON.stringify(item)) : [JSON.stringify(decoded)];
    } catch {
      return hasId ? [body] : [];
    }
  }
}
