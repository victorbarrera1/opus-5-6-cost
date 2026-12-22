"""Cost model for multi-turn conversations on Claude Opus 5.6.

Prices are US dollars per million tokens, from Anthropic's pricing page (see SOURCES.md).
"""

from __future__ import annotations

from dataclasses import dataclass

MTOK = 1_000_000

PRICES = {
    "input": 4.00,
    "output": 20.00,
    "cache_write_5m": 5.00,
    "cache_write_1h": 8.00,
    "cache_read": 0.20,
}
BATCH_MULTIPLIER = 0.5
US_INFERENCE_MULTIPLIER = 1.1
TOOL_SYSTEM_PROMPT_TOKENS = 285
MIN_CACHEABLE_TOKENS = 512


@dataclass(frozen=True)
class Workload:
    """One kind of conversation, repeated `conversations` times.

    prefix: stable tokens at the start of every request (system prompt, tool definitions, documents)
    turn_input: new input tokens per turn (user message or tool results)
    turn_output: output tokens per turn, including thinking
    turns: requests per conversation
    """

    prefix: int
    turn_input: int
    turn_output: int
    turns: int = 1
    conversations: int = 1
    tools: bool = False

    def __post_init__(self):
        for name in ("prefix", "turn_input", "turn_output"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} can't be negative")
        if self.turns < 1 or self.conversations < 1:
            raise ValueError("turns and conversations must be at least 1")

    @property
    def stable_prefix(self) -> int:
        return self.prefix + (TOOL_SYSTEM_PROMPT_TOKENS if self.tools else 0)

    def request_input(self, turn: int) -> int:
        """Input tokens of request number `turn` (1-based): the prefix plus the whole history."""
        return self.stable_prefix + (turn - 1) * (self.turn_input + self.turn_output) + self.turn_input


@dataclass(frozen=True)
class Cost:
    input: float
    cache_write: float
    cache_read: float
    output: float

    @property
    def total(self) -> float:
        return self.input + self.cache_write + self.cache_read + self.output


def conversation_cost(
    work: Workload,
    cache: str = "none",
    hit_rate: float = 1.0,
    batch: bool = False,
    us_inference: bool = False,
) -> Cost:
    """Expected cost of one conversation.

    cache is "none", "5m" or "1h". With caching, each request reads what the previous request
    sent and writes the rest (automatic caching on the last block). A miss, with probability
    1 - hit_rate, writes the whole input at the write price. The first turn always writes.
    """
    if cache not in ("none", "5m", "1h"):
        raise ValueError("cache must be none, 5m or 1h")
    if not 0.0 <= hit_rate <= 1.0:
        raise ValueError("hit_rate must be between 0 and 1")
    multiplier = (BATCH_MULTIPLIER if batch else 1.0) * (US_INFERENCE_MULTIPLIER if us_inference else 1.0)
    write_price = PRICES["cache_write_1h" if cache == "1h" else "cache_write_5m"]
    plain = written = read = 0.0
    for turn in range(1, work.turns + 1):
        total_in = work.request_input(turn)
        if cache == "none" or total_in < MIN_CACHEABLE_TOKENS:
            plain += total_in
            continue
        if turn == 1:
            written += total_in
            continue
        cached = work.request_input(turn - 1)
        written += hit_rate * (total_in - cached) + (1 - hit_rate) * total_in
        read += hit_rate * cached
    output = work.turns * work.turn_output
    return Cost(
        input=plain * PRICES["input"] / MTOK * multiplier,
        cache_write=written * write_price / MTOK * multiplier,
        cache_read=read * PRICES["cache_read"] / MTOK * multiplier,
        output=output * PRICES["output"] / MTOK * multiplier,
    )


def compare(
    work: Workload,
    hit_rate: float = 1.0,
    batch: bool = False,
    us_inference: bool = False,
    hit_rate_1h: float | None = None,
) -> dict:
    """Cost of each cache strategy for all conversations.

    Pauses longer than 5 minutes expire the 5-minute cache but not the 1-hour one, so the
    1-hour cache can have its own hit rate.
    """
    rates = {"none": hit_rate, "5m": hit_rate, "1h": hit_rate if hit_rate_1h is None else hit_rate_1h}
    rows = {}
    for cache in ("none", "5m", "1h"):
        cost = conversation_cost(work, cache, rates[cache], batch, us_inference)
        rows[cache] = {
            "per_conversation": cost.total,
            "total": cost.total * work.conversations,
            "detail": cost,
        }
    return rows


def recommend_ttl(mid_gaps: float, long_gaps_share: float, seconds_apart: bool = False) -> tuple[str, str]:
    """Pick a cache duration from the gaps between requests, following Anthropic's table.

    mid_gaps: share of gaps between consecutive requests that last 5 minutes to an hour.
    long_gaps_share: share of pauses longer than 5 minutes that also run past an hour.
    """
    if seconds_apart:
        return "5m", "Turns arrive seconds apart: keep the 5-minute default."
    if long_gaps_share >= 0.6:
        return "5m", "Most long pauses also run past an hour: keep the 5-minute default."
    if mid_gaps >= 0.05:
        return "1h", "About 1 gap in 20 or more falls between 5 minutes and an hour: use the 1-hour cache."
    return "5m", "Few gaps fall between 5 minutes and an hour: keep the 5-minute default."
