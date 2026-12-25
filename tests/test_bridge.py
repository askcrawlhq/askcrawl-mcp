"""Unit tests for the Python askcrawl-mcp stdio bridge."""

from __future__ import annotations

import http.server
import io
import json
import threading
import unittest
from typing import Any, Dict, List

from askcrawl_mcp.bridge import DEMO_KEY, Bridge, clean_key, parse_sse


class _Handler(http.server.BaseHTTPRequestHandler):
    seen_headers: List[Dict[str, str]] = []

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        msg = json.loads(body)
        _Handler.seen_headers.append({k.lower(): v for k, v in self.headers.items()})
        method = msg.get("method")

        if method == "initialize":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Mcp-Session-Id", "sess-test-1")
            self.end_headers()
            self.wfile.write(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": {"serverInfo": {"name": "AskCrawl"}}}).encode())
            return

        if method == "notifications/initialized":
            self.send_response(202)
            self.end_headers()
            return

        if method == "tools/sse":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            self.wfile.write(b'event: message\ndata: {"jsonrpc":"2.0","id":3,"result":{"ok":true}}\n\n')
            return

        if method == "tools/fail":
            self.send_response(401)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"error":"bad key"}')
            return

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"jsonrpc": "2.0", "id": msg.get("id"), "result": {"tools": ["find", "ask"]}}).encode())


class BridgeTest(unittest.TestCase):
    def setUp(self) -> None:
        _Handler.seen_headers = []
        self.server = http.server.HTTPServer(("127.0.0.1", 0), _Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def test_clean_key_defaults_and_rejects_whitespace(self) -> None:
        self.assertEqual(clean_key(None), DEMO_KEY)
        self.assertEqual(clean_key("   "), DEMO_KEY)
        self.assertEqual(clean_key("ac_EXAMPLE-not-a-real-key-000000000\n"), "ac_EXAMPLE-not-a-real-key-000000000")
        with self.assertRaises(ValueError) as ctx:
            clean_key("ac_secret bad")
        self.assertNotIn("ac_secret", str(ctx.exception))

    def test_parse_sse(self) -> None:
        body = 'event: message\ndata: {"a":1}\n\ndata: {"b":2}\n\n'
        self.assertEqual(parse_sse(body), ['{"a":1}', '{"b":2}'])

    def test_roundtrip_json_notification_sse_and_error(self) -> None:
        bridge = Bridge(api_key=None, url=f"http://127.0.0.1:{self.port}/mcp")
        inp = io.StringIO(
            '{"jsonrpc":"2.0","id":1,"method":"initialize"}\n'
            '{"jsonrpc":"2.0","method":"notifications/initialized"}\n'
            '{"jsonrpc":"2.0","id":2,"method":"tools/list"}\n'
            '{"jsonrpc":"2.0","id":3,"method":"tools/sse"}\n'
            '{"jsonrpc":"2.0","id":4,"method":"tools/fail"}\n'
        )
        out = io.StringIO()
        self.assertEqual(bridge.run(inp, out), 0)
        lines = [json.loads(line) for line in out.getvalue().strip().splitlines()]
        self.assertEqual([m["id"] for m in lines], [1, 2, 3, 4])
        self.assertEqual(bridge.session_id, "sess-test-1")
        self.assertEqual(_Handler.seen_headers[0]["authorization"], f"Bearer {DEMO_KEY}")
        self.assertEqual(_Handler.seen_headers[2]["mcp-session-id"], "sess-test-1")
        self.assertEqual(lines[2]["result"], {"ok": True})
        self.assertIn("401", lines[3]["error"]["message"])


if __name__ == "__main__":
    unittest.main()
