import json
from pathlib import Path

import pytest

from opus56cost import PRICES, Workload, compare, conversation_cost, recommend_ttl

ROOT = Path(__file__).resolve().parent.parent
FACTS = {f["id"]: f for f in json.loads((ROOT / "facts.json").read_text(encoding="utf-8"))}


def test_prices_match_the_pricing_page_quote():
    row = FACTS["F03"]["quote"]
    for key in ("input", "cache_write_5m", "cache_write_1h", "cache_read", "output"):
        assert f"${PRICES[key]:g}".replace("$0.2", "$0.20") in row


def test_cache_multipliers_match_docs():
    assert PRICES["cache_write_5m"] / PRICES["input"] == 1.25
    assert PRICES["cache_write_1h"] / PRICES["input"] == 2
    assert PRICES["cache_read"] / PRICES["input"] == pytest.approx(0.05)


def test_single_request_without_cache():
    cost = conversation_cost(Workload(prefix=1_000_000, turn_input=0, turn_output=1_000_000))
    assert cost.input == pytest.approx(4.0)
    assert cost.output == pytest.approx(20.0)
    assert cost.total == pytest.approx(24.0)


def test_history_grows_every_turn():
    work = Workload(prefix=1000, turn_input=100, turn_output=50, turns=3)
    assert [work.request_input(t) for t in (1, 2, 3)] == [1100, 1250, 1400]


def test_cached_conversation_by_hand():
    work = Workload(prefix=10_000, turn_input=1_000, turn_output=1_000, turns=2)
    cost = conversation_cost(work, "5m")
    # turn 1 writes 11,000; turn 2 reads 11,000 and writes 2,000
    assert cost.cache_write == pytest.approx(13_000 * 5 / 1e6)
    assert cost.cache_read == pytest.approx(11_000 * 0.2 / 1e6)
    assert cost.input == 0
    assert cost.output == pytest.approx(2_000 * 20 / 1e6)


def test_miss_writes_whole_prefix():
    work = Workload(prefix=10_000, turn_input=1_000, turn_output=1_000, turns=2)
    cost = conversation_cost(work, "1h", hit_rate=0.0)
    assert cost.cache_read == 0
    assert cost.cache_write == pytest.approx((11_000 + 13_000) * 8 / 1e6)


def test_short_prompts_are_not_cached():
    cost = conversation_cost(Workload(prefix=100, turn_input=100, turn_output=10), "5m")
    assert cost.cache_write == 0 and cost.input > 0


def test_batch_halves_and_us_adds_ten_percent():
    work = Workload(prefix=50_000, turn_input=2_000, turn_output=3_000, turns=5)
    full = conversation_cost(work, "5m").total
    assert conversation_cost(work, "5m", batch=True).total == pytest.approx(full / 2)
    assert conversation_cost(work, "5m", us_inference=True).total == pytest.approx(full * 1.1)


def test_tools_add_system_prompt_tokens():
    assert Workload(prefix=0, turn_input=0, turn_output=0, tools=True).request_input(1) == 285


def test_long_agent_loop_cache_beats_no_cache():
    work = Workload(prefix=20_000, turn_input=3_000, turn_output=2_000, turns=40, conversations=10)
    rows = compare(work)
    assert rows["5m"]["total"] < rows["1h"]["total"] < rows["none"]["total"]
    assert rows["5m"]["total"] == pytest.approx(rows["5m"]["per_conversation"] * 10)


def test_separate_hit_rate_for_one_hour_cache():
    work = Workload(prefix=30_000, turn_input=500, turn_output=800, turns=8)
    rows = compare(work, hit_rate=0.5, hit_rate_1h=1.0)
    assert rows["1h"]["total"] < rows["5m"]["total"]


def test_break_even_reads():
    # docs: the 5-minute cache saves money after one read, the 1-hour cache after two
    p = PRICES
    assert p["cache_write_5m"] + 1 * p["cache_read"] < 2 * p["input"]
    assert p["cache_write_1h"] + 1 * p["cache_read"] > 2 * p["input"]
    assert p["cache_write_1h"] + 2 * p["cache_read"] < 3 * p["input"]


@pytest.mark.parametrize(
    ("mid", "long", "apart", "expected"),
    [(0.0, 0.0, True, "5m"), (0.1, 0.7, False, "5m"), (0.1, 0.1, False, "1h"), (0.01, 0.0, False, "5m")],
)
def test_recommend_ttl(mid, long, apart, expected):
    assert recommend_ttl(mid, long, apart)[0] == expected


def test_invalid_values():
    with pytest.raises(ValueError):
        Workload(prefix=-1, turn_input=0, turn_output=0)
    with pytest.raises(ValueError):
        conversation_cost(Workload(prefix=1, turn_input=1, turn_output=1), "2h")
    with pytest.raises(ValueError):
        conversation_cost(Workload(prefix=1, turn_input=1, turn_output=1), "5m", hit_rate=2)
