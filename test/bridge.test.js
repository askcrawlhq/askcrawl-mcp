import assert from "node:assert/strict";
import { createServer } from "node:http";
import { test } from "node:test";
import { Bridge, DEMO_KEY, cleanKey, parseSse } from "../src/bridge.js";

test("cleanKey falls back to DEMO_KEY and never leaks key in errors", () => {
  assert.equal(cleanKey(undefined), DEMO_KEY);
  assert.equal(cleanKey("  \n"), DEMO_KEY);
  assert.equal(cleanKey("ac_EXAMPLE-not-a-real-key-000000000\n"), "ac_EXAMPLE-not-a-real-key-000000000");
  assert.throws(
    () => cleanKey("ac_secret bad"),
    (err) => err instanceof Error && !err.message.includes("ac_secret"),
  );
});

test("parseSse extracts JSON payloads", () => {
  assert.deepEqual(parseSse('event: message\ndata: {"a":1}\n\ndata: {"b":2}\n\n'), ['{"a":1}', '{"b":2}']);
});

test("Bridge forwards JSON, 202 notification, SSE, session id and HTTP errors", async () => {
  const seen = [];
  const server = createServer((req, res) => {
    let raw = "";
    req.on("data", (chunk) => { raw += chunk; });
    req.on("end", () => {
      seen.push(req.headers);
      const msg = JSON.parse(raw);
      if (msg.method === "initialize") {
        res.writeHead(200, { "Content-Type": "application/json", "Mcp-Session-Id": "sess-node-1" });
        res.end(JSON.stringify({ jsonrpc: "2.0", id: msg.id, result: { serverInfo: { name: "AskCrawl" } } }));
      } else if (msg.method === "notifications/initialized") {
        res.writeHead(202);
        res.end();
      } else if (msg.method === "tools/sse") {
        res.writeHead(200, { "Content-Type": "text/event-stream" });
        res.end('event: message\ndata: {"jsonrpc":"2.0","id":3,"result":{"ok":true}}\n\n');
      } else if (msg.method === "tools/fail") {
        res.writeHead(401, { "Content-Type": "application/json" });
        res.end('{"error":"bad key"}');
      } else {
        res.writeHead(200, { "Content-Type": "application/json" });
        res.end(JSON.stringify({ jsonrpc: "2.0", id: msg.id, result: { tools: ["find", "ask"] } }));
      }
    });
  });
  await new Promise((done) => server.listen(0, "127.0.0.1", done));
  const { port } = server.address();
  try {
    const bridge = new Bridge({ url: `http://127.0.0.1:${port}/mcp` });
    const r1 = await bridge.forward('{"jsonrpc":"2.0","id":1,"method":"initialize"}');
    const r2 = await bridge.forward('{"jsonrpc":"2.0","method":"notifications/initialized"}');
    const r3 = await bridge.forward('{"jsonrpc":"2.0","id":2,"method":"tools/list"}');
    const r4 = await bridge.forward('{"jsonrpc":"2.0","id":3,"method":"tools/sse"}');
    const r5 = await bridge.forward('{"jsonrpc":"2.0","id":4,"method":"tools/fail"}');

    assert.equal(JSON.parse(r1[0]).id, 1);
    assert.deepEqual(r2, []);
    assert.equal(seen[0].authorization, `Bearer ${DEMO_KEY}`);
    assert.equal(seen[2]["mcp-session-id"], "sess-node-1");
    assert.deepEqual(JSON.parse(r3[0]).result, { tools: ["find", "ask"] });
    assert.deepEqual(JSON.parse(r4[0]).result, { ok: true });
    assert.match(JSON.parse(r5[0]).error.message, /401/);
  } finally {
    server.close();
  }
});
