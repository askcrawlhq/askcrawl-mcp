"""CLI entrypoint for `askcrawl-mcp`."""

from __future__ import annotations

import argparse
import os
import sys
from typing import Optional, Sequence

from .bridge import DEFAULT_URL, DEMO_KEY, __version__, Bridge


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="askcrawl-mcp",
        description="Official stdio MCP server for AskCrawl (43 AI surfaces, sources, searches, screenshots & share links).",
    )
    parser.add_argument("--version", action="version", version=f"askcrawl-mcp {__version__}")
    parser.add_argument("--url", default=os.environ.get("ASKCRAWL_MCP_URL") or DEFAULT_URL, help="Remote AskCrawl MCP URL")
    parser.add_argument("--demo", action="store_true", help="Use the public demo key (free saved sample answers)")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    raw_key = DEMO_KEY if args.demo else os.environ.get("ASKCRAWL_API_KEY")
    try:
        bridge = Bridge(api_key=raw_key, url=args.url)
    except ValueError as exc:
        sys.stderr.write(f"askcrawl-mcp: {exc}\n")
        return 2
    if bridge.api_key == DEMO_KEY:
        sys.stderr.write("askcrawl-mcp: using public demo key (saved samples, free). Set ASKCRAWL_API_KEY for live answers.\n")
    try:
        return bridge.run()
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
