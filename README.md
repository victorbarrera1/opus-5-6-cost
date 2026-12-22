# opus-5-6-cost

![Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

**See what a Claude Opus 5.6 workload costs with no cache, the 5-minute cache, the 1-hour cache and the Batch API.**

![opus-5-6-cost demo](docs/demo.gif)

An agent loop resends the whole conversation on every turn, so without caching its cost grows
with roughly the square of the turn count [F99](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence#why-caching-comes-first). On Claude Opus 5.6 a cache read costs
0.05x the input price [F63](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), so the cache choice often matters more than anything else.
`opus-5-6-cost` prices a conversation turn by turn with the official prices and tells you which
cache duration fits the gaps between your requests.

## Install

```bash
pip install git+https://github.com/victorbarrera1/opus-5-6-cost
```

Python 3.10 or later, no dependencies.

## Use

```bash
opus-5-6-cost prices
opus-5-6-cost estimate --prefix 20000 --input 3000 --output 2000 --turns 40 --conversations 500 --tools
opus-5-6-cost estimate --prefix 8000 --input 500 --output 800 --turns 6 --hit-rate 0.6 \
    --hit-rate-1h 0.98 --mid-gaps 0.1 --long-gaps 0.2   # which cache duration fits your gaps
opus-5-6-cost estimate ... --batch --json        # Batch API, machine-readable
```

| Flag | Meaning |
| ---- | ------- |
| `--prefix` | Stable tokens at the start of every request: system prompt, tool definitions, documents |
| `--input` | New input tokens per turn, such as the user message or tool results |
| `--output` | Output tokens per turn, **including thinking** |
| `--turns` / `--conversations` | Requests per conversation, and how many conversations |
| `--hit-rate` | Share of turns that find the cache (default 1.0) |
| `--hit-rate-1h` | Hit rate with the 1-hour cache, when pauses expire the 5-minute one |
| `--tools` | Adds the 285-token tool-use system prompt to each request |
| `--batch` / `--us` | Batch API (50% off) and `inference_geo: "us"` (1.1x) |
| `--mid-gaps` / `--long-gaps` | Your gaps between requests, for the cache-duration advice |

## The numbers it uses

| What | Value | Source |
| ---- | ----- | ------ |
| Input, output | $4 and $20 per million tokens | [F03](https://platform.claude.com/docs/en/about-claude/pricing) |
| Cache writes | $5 (5 minutes), $8 (1 hour) per million tokens | [F03](https://platform.claude.com/docs/en/about-claude/pricing) [F62](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) |
| Cache reads | $0.20 per million tokens (0.05x input) | [F63](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) |
| Batch API | 50% of standard prices, and it stacks with cache multipliers | [F05](https://platform.claude.com/docs/en/build-with-claude/batch-processing) [F92](https://platform.claude.com/docs/en/about-claude/pricing#prompt-caching) |
| US-only inference | 1.1x every token price | [F100](https://platform.claude.com/docs/en/about-claude/pricing#data-residency-pricing) |
| A cache miss | bills the whole prefix at the write price | [F93](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration) |
| Minimum cacheable prompt | 512 tokens | [F60](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) |
| Tool-use system prompt | 285 tokens per request | [F68](https://platform.claude.com/docs/en/about-claude/pricing) |
| Cache-duration advice | Anthropic's table of gaps between requests | [F94](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration) [F95](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration) [F96](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration) |

## How it counts

Each request is the prefix plus every earlier turn plus the new input. With caching, a request
reads what the previous request sent and writes the rest, as automatic caching on the last block
does. A miss, with probability `1 - hit_rate`, writes the whole input. Output tokens are billed at
the output price.

What it can't tell you:

- **Thinking tokens.** Thinking counts as output and its amount depends on effort and the task
  [F12](https://platform.claude.com/docs/en/build-with-claude/effort#recommended-effort-levels). Put the `usage.output_tokens` you measure on real runs in `--output`.
- **Where the tool-use system prompt sits in the cache.** The docs give its size, not its
  position, so it is counted as part of the stable prefix.
- **Your real hit rate.** Measure `usage.cache_read_input_tokens`.

Anthropic suggests comparing options on cost per completed task, not per token [F98](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence). One
measured example: running at `low` and re-running failures at `high` cost about 40% less than
everything at `high`, at the same pass rate [F97](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence).

All 19 facts used here are in [SOURCES.md](SOURCES.md).

## Disclaimer and license

Unofficial; not affiliated with Anthropic. Prices can change: check the pricing page before
you budget. [MIT](LICENSE).
