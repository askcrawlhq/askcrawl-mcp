"""Zero-dependency stdio-to-Streamable-HTTP bridge for the AskCrawl MCP server."""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from typing import Any, Dict, Iterable, List, Optional, TextIO

__version__ = "0.1.0"
DEFAULT_URL = "https://api.askcrawl.com/mcp"
DEMO_KEY = "ac_DEMO-public-samples-no-charge"
_BAD_KEY = re.compile(r"[\s\x00-\x1f\x7f]")


def clean_key(raw: Optional[str]) -> str:
    """Return a trimmed API key, falling back to DEMO_KEY when unset. Never echoes the key on error."""
    if raw is None:
        return DEMO_KEY
    key = raw.strip()
    if not key:
        return DEMO_KEY
    if _BAD_KEY.search(key):
        raise ValueError("ASKCRAWL_API_KEY contains whitespace or control characters; remove them and try again.")
    return key


def parse_sse(text: str) -> List[str]:
    """Extract JSON payload strings from an SSE (text/event-stream) body."""
    events: List[str] = []
    data_lines: List[str] = []
    for raw_line in text.splitlines():
        line = raw_line.rstrip("\r")
        if not line:
            if data_lines:
                payload = "\n".join(data_lines).strip()
                if payload:
                    events.append(payload)
                data_lines = []
            continue
        if line.startswith("data:"):
            data_lines.append(line[5:].lstrip(" "))
    if data_lines:
        payload = "\n".join(data_lines).strip()
        if payload:
            events.append(payload)
    return events


def _error_reply(msg_id: Any, message: str, code: int = -32000) -> str:
    return json.dumps({"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}, ensure_ascii=False)


class Bridge:
    """Forwards JSON-RPC lines from stdin to AskCrawl's Streamable HTTP MCP endpoint."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        url: str = DEFAULT_URL,
        timeout: float = 120.0,
    ) -> None:
        self.api_key = clean_key(api_key)
        self.url = url
        self.timeout = timeout
        self.session_id: Optional[str] = None

    def forward(self, line: str) -> List[str]:
        raw = line.strip()
        if not raw:
            return []
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            return [_error_reply(None, f"Invalid JSON-RPC message: {exc.msg}", code=-32700)]

        msg_id = parsed.get("id") if isinstance(parsed, dict) else None
        has_id = isinstance(parsed, dict) and "id" in parsed

        headers: Dict[str, str] = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "Authorization": f"Bearer {self.api_key}",
            "User-Agent": f"askcrawl-mcp-python/{__version__}",
        }
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id

        req = urllib.request.Request(self.url, data=raw.encode("utf-8"), headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                sid = resp.headers.get("Mcp-Session-Id")
                if sid:
                    self.session_id = sid
                status = resp.status
                content_type = (resp.headers.get("Content-Type") or "").lower()
                body = resp.read().decode("utf-8", errors="replace").strip()
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace").strip()
            exc.close()
            if not has_id:
                return []
            if body:
                try:
                    err_obj = json.loads(body)
                    if isinstance(err_obj, dict) and "jsonrpc" in err_obj:
                        return [json.dumps(err_obj, ensure_ascii=False)]
                except json.JSONDecodeError:
                    pass
            return [_error_reply(msg_id, f"AskCrawl MCP HTTP {exc.code}: {body[:300] or exc.reason}")]
        except Exception as exc:
            if not has_id:
                return []
            return [_error_reply(msg_id, f"AskCrawl MCP connection error: {exc}")]

        if status in (202, 204) or not body:
            return []
        if "text/event-stream" in content_type:
            return parse_sse(body)
        try:
            decoded = json.loads(body)
        except json.JSONDecodeError:
            return [body] if has_id else []
        if isinstance(decoded, list):
            return [json.dumps(item, ensure_ascii=False) for item in decoded]
        return [json.dumps(decoded, ensure_ascii=False)]

    def run(self, stdin: Iterable[str] = sys.stdin, stdout: TextIO = sys.stdout) -> int:
        for line in stdin:
            for reply in self.forward(line):
                stdout.write(reply + "\n")
                stdout.flush()
        return 0
