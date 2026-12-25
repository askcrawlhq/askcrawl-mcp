#!/usr/bin/env node
import { createInterface } from "node:readline";
import { Bridge, DEFAULT_URL, DEMO_KEY, VERSION } from "../src/bridge.js";

const argv = process.argv.slice(2);
let url = process.env.ASKCRAWL_MCP_URL || DEFAULT_URL;
let forceDemo = false;

for (let i = 0; i < argv.length; i += 1) {
  const arg = argv[i];
  if (arg === "--version" || arg === "-v") {
    process.stdout.write(`askcrawl-mcp ${VERSION}\n`);
    process.exit(0);
  }
  if (arg === "--help" || arg === "-h") {
    process.stdout.write(
      `askcrawl-mcp ${VERSION} — Official stdio MCP server for AskCrawl (46 AI surfaces).\n` +
      "Usage: askcrawl-mcp [--url <url>] [--demo] [--version]\n" +
      "Env:   ASKCRAWL_API_KEY (defaults to public demo key when unset), ASKCRAWL_MCP_URL\n",
    );
    process.exit(0);
  }
  if (arg === "--demo") {
    forceDemo = true;
  } else if (arg === "--url" && argv[i + 1]) {
    url = argv[i + 1];
    i += 1;
  } else {
    process.stderr.write(`askcrawl-mcp: unknown argument "${arg}". Run with --help for usage.\n`);
    process.exit(2);
  }
}

let bridge;
try {
  bridge = new Bridge({ apiKey: forceDemo ? DEMO_KEY : process.env.ASKCRAWL_API_KEY, url });
} catch (err) {
  process.stderr.write(`askcrawl-mcp: ${err.message}\n`);
  process.exit(2);
}

if (bridge.apiKey === DEMO_KEY) {
  process.stderr.write("askcrawl-mcp: using public demo key (saved samples, free). Set ASKCRAWL_API_KEY for live answers.\n");
}

const rl = createInterface({ input: process.stdin, crlfDelay: Infinity });
// Serialize requests cleanly so responses preserve order and session IDs propagate after initialize.
let chain = Promise.resolve();
rl.on("line", (line) => {
  chain = chain.then(async () => {
    const replies = await bridge.forward(line);
    for (const reply of replies) process.stdout.write(`${reply}\n`);
  });
});
rl.on("close", () => {
  chain.then(() => process.exit(0));
});
