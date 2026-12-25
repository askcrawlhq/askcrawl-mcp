# Changelog

## 0.1.1 (2026-12-25)

- README: remove unpublished PyPI installation instructions; document `npx -y askcrawl-mcp` (npm) and direct remote HTTP (`https://api.askcrawl.com/mcp`) only.

## 0.1.0 (2026-12-25)

- First release on npm (`npx -y askcrawl-mcp`).
- Zero-dependency stdio bridge to AskCrawl's hosted MCP server (`https://api.askcrawl.com/mcp`), exposing all 14 tools (46 AI surfaces, sources, search queries, screenshots, share links, social post details and visibility reports).
- Works out of the box with the public demo key when `ASKCRAWL_API_KEY` is unset; uses your own key when set.
