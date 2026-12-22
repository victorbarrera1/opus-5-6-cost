import json

from opus56cost.cli import main


def test_prices(capsys):
    assert main(["prices"]) == 0
    out = capsys.readouterr().out
    assert "$4.00" in out and "platform.claude.com/docs/en/about-claude/pricing" in out


def test_estimate_text_and_json(capsys):
    args = ["estimate", "--prefix", "20000", "--input", "2000", "--output", "3000", "--turns", "20"]
    assert main(args + ["--conversations", "100", "--mid-gaps", "0.1", "--long-gaps", "0.1"]) == 0
    out = capsys.readouterr().out
    assert "5-minute cache" in out and "1-hour cache" in out and "Cheapest" in out
    assert "use the 1-hour cache" in out
    assert main(args + ["--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert set(data) == {"none", "5m", "1h"}


def test_estimate_rejects_bad_values(capsys):
    assert main(["estimate", "--prefix", "1", "--input", "1", "--output", "1", "--hit-rate", "3"]) == 2
