# Sources

Every fact below was read on the official page on 22 December 2026. `facts.json` keeps the exact
quote from each page, and `python tools/verify_sources.py` checks that the quote is still there.

| ID | Fact | Page |
| -- | ---- | ---- |
| F03 | Prices per million tokens: $4 input, $5 for 5-minute cache writes, $8 for 1-hour cache writes, $0.20 for cache reads, $20 output. | [about-claude/pricing](https://platform.claude.com/docs/en/about-claude/pricing) |
| F04 | Batch prices are $2 input and $10 output per million tokens. | [about-claude/pricing](https://platform.claude.com/docs/en/about-claude/pricing) |
| F05 | The Message Batches API charges 50% of standard prices. | [build-with-claude/batch-processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing) |
| F12 | Thinking counts toward `max_tokens` even when its text is not returned. | [build-with-claude/effort#recommended-effort-levels](https://platform.claude.com/docs/en/build-with-claude/effort#recommended-effort-levels) |
| F46 | If commands outlast the 5-minute cache, the 1-hour cache cut cost by about 20–25% in Anthropic's testing. | [build-with-claude/prompt-engineering/prompting-claude-opus-5-6#cache-for-long-commands](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6#cache-for-long-commands) |
| F60 | The minimum cacheable prompt is 512 tokens. | [build-with-claude/prompt-caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) |
| F62 | 5-minute cache writes cost 1.25x base input, 1-hour writes cost 2x. | [build-with-claude/prompt-caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) |
| F63 | Cache reads cost 0.05x base input. | [build-with-claude/prompt-caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) |
| F68 | With tools, the API adds a 285-token tool-use system prompt. | [about-claude/pricing](https://platform.claude.com/docs/en/about-claude/pricing) |
| F92 | The 5-minute cache pays off after one read and the 1-hour cache after two; cache multipliers stack with the Batch discount and data residency. | [about-claude/pricing#prompt-caching](https://platform.claude.com/docs/en/about-claude/pricing#prompt-caching) |
| F93 | A cache miss bills the whole prefix at the write price. | [about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration) |
| F94 | Use the 1-hour cache when about 1 gap in 20 or more falls between 5 minutes and an hour and few run over an hour. | [about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration) |
| F95 | Keep the 5-minute default when most pauses longer than 5 minutes also run past an hour. | [about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration) |
| F96 | Keep the 5-minute default when turns arrive seconds apart. | [about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence#pick-the-cache-duration) |
| F97 | When outputs can be checked, running at `low` and re-running failures at `high` cost about 40% less at the same pass rate in Anthropic's tests. | [about-claude/models/optimizing-for-cost-and-intelligence](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) |
| F98 | Compare options on cost per completed task, not per token. | [about-claude/models/optimizing-for-cost-and-intelligence](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) |
| F99 | Without caching, an agent loop resends the whole conversation each turn, so cost grows with roughly the square of the turn count. | [about-claude/models/optimizing-for-cost-and-intelligence#why-caching-comes-first](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence#why-caching-comes-first) |
| F100 | `inference_geo: "us"` multiplies every token price by 1.1. | [about-claude/pricing#data-residency-pricing](https://platform.claude.com/docs/en/about-claude/pricing#data-residency-pricing) |
| F101 | Fast mode can't be combined with the Batch API. | [about-claude/pricing](https://platform.claude.com/docs/en/about-claude/pricing) |
