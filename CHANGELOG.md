# Changelog

## 0.1.2 (unreleased)

- 每单最多 100 题、500 条回答。20 个客户分 20 单，每单 60 条。元宝 App 提供官方分享长图，DeepSeek App 提供官方分享页截图。
- Document the Python 3.9+ stdio bridge and the same free `--demo` mode in both clients. First release on PyPI (`uvx askcrawl-mcp --demo`).

- Correct the examples. Each job accepts up to 100 prompts and 500 answers. Yuanbao App supplies an official share image and link. DeepSeek App supplies a screenshot of the official share page. Check the selected tier before requesting evidence.

## 0.1.1 (2026-12-25)

- README: remove unpublished PyPI installation instructions; document `npx -y askcrawl-mcp` (npm) and direct remote HTTP (`https://api.askcrawl.com/mcp`) only.

## 0.1.0 (2026-12-25)

- First release on npm (`npx -y askcrawl-mcp`).
- Zero-dependency stdio bridge to AskCrawl's hosted MCP server (`https://api.askcrawl.com/mcp`), exposing all 14 tools (46 AI surfaces, sources, search queries, screenshots, share links, social post details and visibility reports).
- Works out of the box with the public demo key when `ASKCRAWL_API_KEY` is unset; uses your own key when set.
