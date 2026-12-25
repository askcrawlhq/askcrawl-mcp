# askcrawl-mcp

Official MCP server for [AskCrawl](https://www.askcrawl.com) (Model Context Protocol). Connect **Claude Desktop, Claude Code, Cursor, Codex, Windsurf or any stdio MCP client** to AskCrawl's hosted MCP service (`https://api.askcrawl.com/mcp`) and query **46 real AI surfaces**: the websites of ChatGPT, Perplexity, Gemini, Google AI Overviews and Google AI Mode, plus the websites and mobile apps of Doubao (豆包), DeepSeek, Yuanbao (元宝), Qwen (千问), Kimi and ERNIE (文心). Every reply returns the full answer text, cited vs found sources (28 surfaces), AI search queries (23 surfaces), product cards (11 surfaces), optional full-page screenshots (23 surfaces, 21 with conditional `screenshot_if_mentioned`), platform share links (19 surfaces) and 12-month SHA-256 evidence, with 31-province and up to 241-country targeting—plus 30 companion data endpoints including social search and cited post details (`/v1/posts/details/get`) across 8 Chinese social platforms, Reddit and YouTube.

<!-- prices:start -->
**46 platforms, from $0.0013 per answer.** ChatGPT $0.0018, Google AI Overviews $0.0016, Gemini $0.00225, Perplexity $0.0032, Doubao website from $0.00625, Doubao, Yuanbao and Qwen apps $0.0191, DeepSeek API $0.0064, DeepSeek app $0.0221. New accounts get $0.20 of trial credit for answers that cost up to $0.03 each, add-ons included: enough for about 111 ChatGPT answers or 10 from the Doubao app. [All prices](https://www.askcrawl.com/pricing/) · [中文说明](#中文说明)
<!-- prices:end -->

[PyPI (`askcrawl-mcp`)](https://pypi.org/project/askcrawl-mcp/) · [npm (`askcrawl-mcp`)](https://www.npmjs.com/package/askcrawl-mcp) · [Python SDK (`askcrawl`)](https://pypi.org/project/askcrawl/) · [Node.js SDK (`askcrawl`)](https://www.npmjs.com/package/askcrawl) · [MCP Docs](https://www.askcrawl.com/docs/mcp/)

## 中文说明

**AskCrawl 官方 MCP 服务（`askcrawl-mcp`）：让 Claude Desktop、Claude Code、Cursor、Codex 等 AI 助手直接采集豆包、DeepSeek、元宝、千问、Kimi、文心、ChatGPT、Perplexity、Gemini、Google AI 概览等 46 个真实网页和手机 App 的回答、引用来源、AI 搜索词、商品卡、整屏截图和平台官方分享链接。**

- **开箱即用，零依赖：** 不配 Key 时自动走公开演示 Key（返回存好的真实样例，免费）；配好 `ASKCRAWL_API_KEY` 即刻实时采集。Python 用 `uvx askcrawl-mcp`，Node.js 用 `npx -y askcrawl-mcp`，也支持客户端直连远程地址 `https://api.askcrawl.com/mcp`。
- **整屏截图、官方分享链接与 12 个月留证：** 23 个入口支持整屏截图（21 个支持 `screenshot_if_mentioned` 提到目标品牌才截并计费），19 个入口附平台官方分享链接，每条回答默认留存原始返回与 SHA-256 校验值 12 个月。
<!-- cost-zh:start -->
- **国内国外 46 个入口，一个 AskCrawl Key，一种返回格式。** 除了上面这些，还有百度 AI 搜索、夸克搜索、抖音 AI 搜、小红书点点、微信搜一搜 AI、知乎直答。
- **AskCrawl 按条付费，没有月费，没采到不收费。** 豆包网页每条约 ¥0.042 起，豆包 App、元宝 App、千问 App 约 ¥0.128，DeepSeek App 约 ¥0.148，ChatGPT 网页约 ¥0.012。新账户送 $0.20，约够 10 条豆包 App。提交前免费报价，可能超过你设的上限就不提交。
- **服务商给多个客户定期采：** 20 个客户、每家 10 个问题，在豆包网页（未登录）、千问网页、百度 AI 搜索、DeepSeek 官方接口、元宝网页、Kimi 网页各问一次，共 1,200 条，约 $12.67（约 ¥85），一次提交，结果一张表。
<!-- cost-zh:end -->
- **14 个内置工具，同一个 Key 贯通社媒穿透与品牌可见度报告：** 查引擎和单价（`find`、`describe`）、先报价再采集（`ask`、`job`、`answer`）、品牌推荐与 95% 置信区间可见度报告（`brands`、`report`）、定时监测（`monitor`），以及抖音/小红书/公众号/视频号/知乎/B 站/微博/快手/Reddit/YouTube 搜索与被引原帖详情（`call`）。

## Quick setup (zero dependencies)

### Option 1: Direct remote MCP (Streamable HTTP — no local install)

Clients that support remote MCP (Claude Code, Cursor, Codex) can connect straight to `https://api.askcrawl.com/mcp`:

```json
{
  "mcpServers": {
    "askcrawl": {
      "url": "https://api.askcrawl.com/mcp"
    }
  }
}
```

### Option 2: Local stdio MCP via `uvx` (Python) or `npx` (Node.js)

For Claude Desktop and any stdio MCP host, run `askcrawl-mcp` directly. Without `ASKCRAWL_API_KEY`, it runs in free demo mode using saved real answers. Create a live key in the [AskCrawl console](https://www.askcrawl.com/console/keys/?utm_source=askcrawl-mcp).

**Python (`uvx` or `pip install askcrawl-mcp`):**

```json
{
  "mcpServers": {
    "askcrawl": {
      "command": "uvx",
      "args": ["askcrawl-mcp"],
      "env": {
        "ASKCRAWL_API_KEY": "your_key_here"
      }
    }
  }
}
```

**Node.js (`npx` or `npm install -g askcrawl-mcp`):**

```json
{
  "mcpServers": {
    "askcrawl": {
      "command": "npx",
      "args": ["-y", "askcrawl-mcp"],
      "env": {
        "ASKCRAWL_API_KEY": "your_key_here"
      }
    }
  }
}
```

## 14 MCP tools included

| Tool | What it does | Cost |
|---|---|---|
| `find`, `describe` | Discover all 46 AI surfaces, 30 data endpoints, parameters and prices | Free |
| `ask` | Free price quote (`quote_only: true`), or submit prompts across multiple AI surfaces with `max_price` and `idempotency_key` | Free quote / per answer |
| `job`, `update_job`, `answer` | Check job progress, retry only failed answers, read full answers, screenshots, share links and SHA-256 evidence | Free (retry per answer) |
| `brands`, `report`, `saved` | Who each AI recommends (with evidence sentence), visibility & citation rates with 95% intervals, saved reports | Free |
| `call` | Call any companion data endpoint: 8 Chinese social platforms + Reddit/YouTube search & `/v1/posts/details/get`, historical citation lookup (`/v1/questions/mentions/list`), SERP & web content | Per call |
| `monitor`, `monitors`, `monitor_runs` | Create and inspect daily/weekly scheduled AI monitoring with hard spending limits | Per answer |
| `account` | Check balance and account limits | Free |

## What you pay

- **Free quotes before spending:** every `ask` call can run with `quote_only: true` first, and `max_price` caps the whole job.
- **No charge for failed captures:** failed answers stay visible with `failure_reason` and cost $0. Answered, no-answer and refused results are charged ([how each outcome is billed](https://www.askcrawl.com/pricing/#outcomes)).
- **No monthly fee:** prepaid credit from $10 that never expires; new accounts get $0.20 of trial credit.

## Also available

- **Python SDK:** [`askcrawl` on PyPI](https://pypi.org/project/askcrawl/) · [GitHub](https://github.com/askcrawlhq/askcrawl-python)
- **Node.js SDK:** [`askcrawl` on npm](https://www.npmjs.com/package/askcrawl) · [GitHub](https://github.com/askcrawlhq/askcrawl-node)
- **Claude Code / Codex / Cursor plugin (4 GEO skills + MCP):** [`askcrawl-plugin`](https://github.com/askcrawlhq/askcrawl-plugin)
- **One-command open-source tracker:** [`ai-visibility-tracker`](https://github.com/askcrawlhq/ai-visibility-tracker)
- **LangChain tool & loader:** [`langchain-askcrawl`](https://pypi.org/project/langchain-askcrawl/)

MIT licensed. Use of the service is governed by the [AskCrawl terms](https://www.askcrawl.com/terms/). Operated by Aurevant LLC. Not affiliated with the AI platforms named here. Questions: support@askcrawl.com
