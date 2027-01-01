# AskCrawl MCP for China AI visibility

Check Doubao, DeepSeek, Yuanbao, Qwen and RedNote Diandian in your assistant.

AskCrawl 标明来源是明引、只列还是未知。 [HTTP & evidence](#http-and-evidence)

<!-- fees:start -->
豆包、元宝、千问 App 基础版每条 `$0.0191`（约 ¥0.128）。没采到（failed）免费，拒答（refused）和无回答（no_answer）收费。无月费，`$10` 起充，充值余额不过期。

新账户送 `$0.20`，约够 10 条豆包 App。试用单条含附加项不超过 `$0.03`，同时未结最多 100 条。
<!-- fees:end -->

`--demo` 免注册，只读免费固定样例。去掉 `--demo` 并设置自己的 `ASKCRAWL_API_KEY` 才能问自己的题，按条收费。

- Node.js 18+ 用 `npx -y askcrawl-mcp --demo`。
- Python 3.9+ 用 `uvx askcrawl-mcp --demo`，或先 `pip install askcrawl-mcp` 再用 `askcrawl-mcp --demo`。

调用 `ask`，凭 `item.id` 查 `job`，再用元宝的回答编号查 `answer`。

```json
{"prompts":["500元以内的降噪耳机哪款值得买？"],"engines":["yuanbao.app"],"samples":1,"max_price":"0.02","idempotency_key":"demo-1"}
```

元宝说“通勤降噪首选”，这是推荐。只看顺序无法判断。`cited` 为 `true` 才是明引，`false` 只列出，`null` 或缺失表示未知。

自有任务用 `brands` 免费查推荐、只提到或劝退。传 `job_id`、`brands` 和 `answer_ids` 看逐条判断及原句。

若 `_note` 提示分段，保留 `answer_id`，加 `part: 2` 继续读到末段。这条样例分两段，合计 9 条明引、19 条只列出。

## HTTP and evidence

[AskCrawl compared 30 prompts on December 23, 2026](https://www.askcrawl.com/research/doubao-app-vs-ark-api/?ref=askcrawl-mcp&utm_source=askcrawl-mcp). Across the 29 prompts with app URLs, Ark web search also listed 0.5% of them on average. Keep apps, websites and official APIs separate in reports.

This Node.js 18+ (`.mjs`) example reads a free saved Yuanbao answer. The demo job may already be complete. For live collection, read `key` from `ASKCRAWL_API_KEY` and change the request ID for each new job. Reuse it after a timeout. The SDK’s `max_price` becomes the HTTP `X-Max-Price` header. One live question here costs at most `$0.0191`.

```javascript
import { setTimeout as wait } from "node:timers/promises";

const base = "https://api.askcrawl.com/v1";
const key = "ac_DEMO-public-samples-no-charge";
const max_price = "0.0191";
const payload = { prompts: ["500元以内的降噪耳机哪款值得买？"], engines: ["yuanbao.app"], samples: 1 };

async function call(path, body) {
  const headers = { Authorization: "Bearer " + key };
  if (body) {
    headers["Content-Type"] = "application/json";
    headers["Idempotency-Key"] = "askcrawl-mcp-yuanbao-run-1";
    headers["X-Max-Price"] = max_price;
  }
  const res = await fetch(base + path, {
    method: body ? "POST" : "GET", headers, body, signal: AbortSignal.timeout(30000)
  });
  if (!res.ok) throw Error(await res.text());
  return (await res.json()).data;
}

let { item: job } = await call("/answers", JSON.stringify(payload));
console.log(job.id);
while (job.counts.pending) {
  await wait((job.retry_after_seconds || 15) * 1000);
  job = (await call("/jobs/" + job.id)).item;
}
for (const a of (await call("/answers?limit=100&job_id=" + job.id)).items)
  if (a.engine === "yuanbao.app") console.log(a.status, a.text, a.citations);
```

For a live answer, call `GET /v1/answers/{id}/evidence`. Check the **SHA-256** of the file from `raw_url` against `sha256`. Request `screenshot: true` only on supported surfaces and re-quote first. A captured Yuanbao share image adds `$0.0191`. Keep `screenshot_url` and the platform’s `share_url` separate. For larger result sets, follow `page.next_cursor` until empty.

## 从报价到核对原文

采自己的题需去掉 `--demo`，在客户端环境里设置自己的 `ASKCRAWL_API_KEY` 并重启。

1. 用 `find` 搜“豆包 App”，再用 `describe` 查 `ids: ["doubao.app"]` 的单价和可选凭证。
2. 给 `ask` 下列参数，只报价。另核余额、试用单价与未结条数。
3. 用户同意后才去掉 `quote_only`，其余输入不变。填 `max_price` 为报价上限，为这次请求新建 `idempotency_key`，断线重试沿用原值，提交一次，记下任务编号。
4. 用 `job` 查 `job_id`，再用 `answer` 查 `answer_id`。对照原句、来源和时间。用 `brands` 免费核对自有任务，传 `job_id` 和 `brands: [{"brand":"索尼"}]` 看汇总。用 `answer_ids` 指定回答编号列表，核对 `answers[].brands[].judgment` 里的 `recommendation` 和 `evidence.text`。模型判断要对照原文。元宝 App 可加官方分享长图和平台分享链接，DeepSeek App 可加官方分享页截图和链接。下面的基础版不加图。
5. 有 `failed` 才用 `update_job` 和原 `job_id`，先 `action: "quote_retry"`，再征得同意，用 `action: "retry"`、`quote_id` 和 `max_price` 只补失败项。

```json
{"prompts":["通勤用哪款降噪耳机？"],"engines":["doubao.app"],"samples":1,"quote_only":true}
```

元宝和 DeepSeek App 的图片按条计费。截到才另收 `$0.0191`，只加图时每条最高分别为 `$0.0382` 和 `$0.0412`，都超出试用单条上限，需先充值。最低充值 `$10`。

每单 1～100 题，每题在每个端问 1～100 次。题数 × 不重复的端数 × 次数 ≤ 500。超过上限请分单，MCP 不代拆。

<!-- prices:start -->
**From `$0.0013` per answer.** ChatGPT `$0.0018`, Google AI Overviews `$0.0016`, Gemini `$0.00225`, Perplexity `$0.0032`, Doubao website from `$0.00625`, Doubao, Yuanbao and Qwen apps `$0.0191`, DeepSeek API `$0.0064`, DeepSeek app `$0.0221`. New accounts get `$0.20` of trial credit for answers that cost up to `$0.03` each, add-ons included (at most 100 outstanding trial answers): enough for about 111 ChatGPT answers or 10 from the Doubao app. [All prices](https://www.askcrawl.com/pricing/?ref=askcrawl-mcp&utm_source=askcrawl-mcp) · [中文说明](#中文说明)
<!-- prices:end -->

[PyPI](https://pypi.org/project/askcrawl-mcp/) · [npm (`askcrawl-mcp`)](https://www.npmjs.com/package/askcrawl-mcp) · [Python SDK (`askcrawl`)](https://pypi.org/project/askcrawl/) · [Node.js SDK (`askcrawl`)](https://www.npmjs.com/package/askcrawl) · [MCP Docs](https://www.askcrawl.com/docs/mcp/?ref=askcrawl-mcp&utm_source=askcrawl-mcp)

## 中文说明

- **开箱即用，零依赖：** 不配 Key 时自动走公开演示 Key（返回存好的真实样例，免费）；自带 `ASKCRAWL_API_KEY` 可在确认后提交自己的问题。Node.js 用 `npx -y askcrawl-mcp`，也支持客户端直连远程地址 `https://api.askcrawl.com/mcp`。
<!-- cost-zh:start -->
- **一个 AskCrawl Key，一种返回格式。** 还可问百度 AI 搜索、夸克搜索、抖音 AI 搜、小红书点点（App）、微信搜一搜 AI、知乎直答。
- **AskCrawl 按条付费，没有月费，没采到不收费。** 豆包网页每条约 ¥0.042 起，豆包 App、元宝 App、千问 App 约 ¥0.128，DeepSeek App 约 ¥0.148，ChatGPT 网页约 ¥0.012。新账户送 `$0.20`，约够 10 条豆包 App。提交前免费报价，可能超过你设的上限就不提交。
- **付费分单（需充值）。** 20 个客户、每家 10 个问题，在豆包网页（未登录）、千问网页、百度 AI 搜索、DeepSeek 官方接口、元宝网页、Kimi 网页各问一次。每户一单 60 条，`$0.6335`。20 单共 1,200 条，约 `$12.67`（约 ¥85）。逐户报价，核对总预算并确认后分单提交，结果可合成一张表。每单最多 100 题、500 条回答。
<!-- cost-zh:end -->
- **查回答和来源。** 查引擎和单价（`find`、`describe`）、先报价再采集（`ask`、`job`、`answer`）、品牌推荐与 95% 置信区间可见度报告（`brands`、`report`）、定时监测（`monitor`），以及抖音/小红书/公众号/视频号/知乎/B 站/微博/快手/Reddit/YouTube 搜索与被引原帖详情（`call`）。

For Yuanbao and DeepSeek apps, an image adds `$0.0191` only when captured. With no other add-ons, the maximum is `$0.0382` for Yuanbao and `$0.0412` for DeepSeek. Top up before requesting images.

## Compare two websites on one question

On December 2, 2026, we asked “Which noise-cancelling headphones are best for long flights?” These are the first sentences from [rows 81 and 83 in the public sample](https://www.askcrawl.com/guides/ai-visibility-report-for-boss/answers-en.csv). The domains below are the first two listed with each answer. The list alone cannot tell you which sentence cites a page.

- ChatGPT web, 02:53 UTC (soundguys.com, rtings.com). “For long flights, I'd narrow it down to **Bose QuietComfort Ultra (2nd Gen) and Sony WH-1000XM6**.”
- Perplexity web, 02:53 UTC (rtings.com, itechlevel.com). “The Sony WH-1000XM6 is the top pick for long flights.”

To price a new comparison, call `ask` with the following input. This only requests a quote. Confirm the charge before submitting the same question and engines with `max_price` and a new `idempotency_key`. Read the job and both answers. New results can differ.

```json
{"prompts":["Which noise-cancelling headphones are best for long flights?"],"engines":["chatgpt.web","perplexity.web"],"samples":1,"quote_only":true}
```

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

### Option 2: Local stdio MCP via `npx` (Node.js)

For Claude Desktop and any stdio MCP host, run `askcrawl-mcp` via `npx` (or `npm install -g askcrawl-mcp`). Without `ASKCRAWL_API_KEY`, it runs in free demo mode using saved real answers. Create a live key in the [AskCrawl console](https://www.askcrawl.com/console/keys/?ref=askcrawl-mcp&utm_source=askcrawl-mcp).

```json
{
  "mcpServers": {
    "askcrawl": {
      "command": "npx",
      "args": ["-y", "askcrawl-mcp"],
      "env": {}
    }
  }
}
```

### Option 3: Local stdio MCP via Python

For the Python bridge, run `pip install askcrawl-mcp` in a Python 3.9+ environment. Use the full path to the installed executable if your client cannot find it. With `--demo` you get saved answers even if a key is set. For live collection, remove the flag and set `ASKCRAWL_API_KEY` in the client environment.

```json
{"mcpServers":{"askcrawl":{"command":"askcrawl-mcp","args":["--demo"]}}}
```

## Glama MCP Server

Before installing, browse all 14 tools and check the ratings on [AskCrawl’s Glama server page](https://glama.ai/mcp/servers/askcrawlhq/askcrawl-mcp). Try a tool online with [MCP Inspector](https://glama.ai/mcp/inspector).

<a id="14-mcp-tools-included"></a>

## MCP tools included

| Tool | What it does | Cost |
|---|---|---|
| `find`, `describe` | Discover AI surfaces, data endpoints, parameters and prices | Free |
| `ask` | Free price quote (`quote_only: true`), or submit prompts across multiple AI surfaces with `max_price` and `idempotency_key` | Free quote / per answer |
| `job`, `update_job`, `answer` | Check job progress, retry only failed answers, read full answers, screenshots, share links and SHA-256 evidence | Free reads / paid retry |
| `brands`, `report`, `saved` | Who each AI recommends (with evidence sentence), visibility & citation rates with 95% intervals, saved reports | Free |
| `call` | Call any companion data endpoint: Chinese social platforms + Reddit/YouTube search & `/v1/posts/details/get`, historical citation lookup (`/v1/questions/mentions/list`), SERP & web content | Per call |
| `monitor`, `monitors`, `monitor_runs` | Create and inspect daily/weekly scheduled AI monitoring with hard spending limits | Per answer |
| `account` | Check balance and account limits | Free |

## What you pay

- **Free quotes before spending:** every `ask` call can run with `quote_only: true` first, and `max_price` caps the whole job.
- **No charge for failed captures:** failed answers stay visible with `failure_reason` and cost `$0`. Answered, no-answer and refused results are charged ([how each outcome is billed](https://www.askcrawl.com/pricing/?ref=askcrawl-mcp&utm_source=askcrawl-mcp#outcomes)).
- **No monthly fee:** prepaid credit from `$10` that never expires; new accounts get `$0.20` of trial credit.

## Also available

- [China + Global AI Visibility Monitor](https://github.com/askcrawlhq/china-global-geo-starter) is an MIT-licensed Next.js starter with free demo answers. Deploy it to Vercel without a database.
- **Python SDK:** [`askcrawl` on PyPI](https://pypi.org/project/askcrawl/) · [GitHub](https://github.com/askcrawlhq/askcrawl-python)
- **Node.js SDK:** [`askcrawl` on npm](https://www.npmjs.com/package/askcrawl) · [GitHub](https://github.com/askcrawlhq/askcrawl-node)
- **Claude Code / Codex / Cursor plugin (4 GEO skills + MCP):** [`askcrawl-plugin`](https://github.com/askcrawlhq/askcrawl-plugin)
- **One-command open-source tracker:** [`ai-visibility-tracker`](https://github.com/askcrawlhq/ai-visibility-tracker)
- **LangChain tool & loader:** [`langchain-askcrawl`](https://pypi.org/project/langchain-askcrawl/)

For MCP integration questions, email support@askcrawl.com. You can reuse the code under the MIT license. Review the [service agreement](https://www.askcrawl.com/terms/?ref=askcrawl-mcp&utm_source=askcrawl-mcp) before sending requests. The operator, Aurevant LLC, has no affiliation with the AI platforms.
