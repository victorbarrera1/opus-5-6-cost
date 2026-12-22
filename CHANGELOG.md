# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-22

### Added

- A turn-by-turn cost model for conversations with no cache, the 5-minute cache and the 1-hour cache.
- Batch API, US-only inference, cache misses, the 512-token minimum and the tool-use system prompt.
- Cache-duration advice from Anthropic's table of gaps between requests.
- `opus-5-6-cost prices` and `opus-5-6-cost estimate`, with `--json`.
- `facts.json`, `SOURCES.md` and `tools/verify_sources.py` to check every source.
- Issue and pull request templates, and a CI workflow that runs only when started by hand.

