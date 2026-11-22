from decimal import Decimal
from pathlib import Path

import pytest

from atlas.config import ConfigError, Limits, ReasoningConfig, load_job, load_limits, load_models
from atlas.money import format, from_micro, to_micro

CONFIG = Path(__file__).resolve().parents[1] / "config"
JOB = """name: sample
schedule: "0 7 * * 1"
tier: t2
steps:
  - id: gather
    tier: t1
    tools: [rss_read, fetch_url]
    sources: [config/allowlist.yaml#tradie_ai]
  - id: brief
    prompt: prompts/brief.md
output: {type: markdown, path: "out/{date}-brief.md"}
limits: {max_tool_calls: 40, max_fetch_bytes: 400000, per_run_usd: 0.25}
approval: {external_actions: require}
"""


def test_defaults():
    assert load_limits(CONFIG / "limits.yaml") == Limits(300000, 1000000, 20000000)
    models = load_models(CONFIG / "models.yaml")
    assert models.fallbacks == {"t1": "t2", "t2": "t1"}
    assert [
        (tier.model, tier.price_in_micro, tier.price_out_micro, tier.max_out, tier.manual_only, tier.reasoning)
        for tier in models.tiers.values()
    ] == [
        ("deepseek/deepseek-v4.1-flash", 50000, 200000, 1500, False, ReasoningConfig(effort="low")),
        ("google/gemini-3.8-flash", 825000, 4125000, 3000, False, ReasoningConfig(effort="low")),
        ("anthropic/claude-sonnet-5.5", 2000000, 10000000, 4000, False, ReasoningConfig(effort="low")),
        ("anthropic/claude-opus-5.5", 4000000, 20000000, 4000, True, ReasoningConfig(effort="low")),
    ]


@pytest.mark.parametrize("tail", ["", ", per_run_usd: 0.25"])
def test_load_job(tmp_path, tail):
    path = tmp_path / "job.yaml"
    path.write_text(JOB.replace(", per_run_usd: 0.25", tail))
    job = load_job(path, load_limits(CONFIG / "limits.yaml"), load_models(CONFIG / "models.yaml"))
    assert job.per_run_micro == (250000 if tail else 300000)
    assert job.steps[0].tools == ("rss_read", "fetch_url")
    assert job.steps[1].tier == "t2"


@pytest.mark.parametrize("bad", [
    "bad: [", "per_run_usd: 0.30\nper_run_usd: 0.32",
    "per_run_usd: 0.30\nper_day_usd: 1\nper_month_usd: 20\nextra: false",
    "per_run_usd: 0.0000001\nper_day_usd: 1\nper_month_usd: 20",
])
def test_invalid_limits(tmp_path, bad):
    path = tmp_path / "limits.yaml"
    path.write_text(bad)
    with pytest.raises(ConfigError):
        load_limits(path)


@pytest.mark.parametrize("replacement", [
    "per_run_usd: 0.300001", "unexpected: 0.25",
])
def test_invalid_job_limits(tmp_path, replacement):
    path = tmp_path / "job.yaml"
    path.write_text(JOB.replace("per_run_usd: 0.25", replacement))
    with pytest.raises(ConfigError):
        load_job(path, load_limits(CONFIG / "limits.yaml"))


@pytest.mark.parametrize("price_fields", ["in: 5", "in: 5, out: 10, extra: 0", "in: 5, out: -1"])
def test_invalid_models(tmp_path, price_fields):
    path = tmp_path / "models.yaml"
    path.write_text(f"tiers:\n  t1: {{model: test/model, max_out: 10, {price_fields}}}\nfallbacks: {{}}\n")
    with pytest.raises(ConfigError):
        load_models(path)


@pytest.mark.parametrize("reasoning", [
    "{effort: low, max_tokens: 128}",
    "{effort: extreme}",
    "{exclude: true}",
    "{enabled: maybe}",
    "{}",
    "low",
])
def test_invalid_reasoning(tmp_path, reasoning):
    path = tmp_path / "models.yaml"
    path.write_text(
        "tiers:\n  t1: {model: test/model, in: 5, out: 10, max_out: 10, "
        f"reasoning: {reasoning}}}\nfallbacks: {{}}\n"
    )
    with pytest.raises(ConfigError):
        load_models(path)


def test_reasoning_defaults_and_overrides(tmp_path):
    path = tmp_path / "models.yaml"
    path.write_text(
        "tiers:\n"
        "  t1: {model: test/a, in: 5, out: 10, max_out: 10}\n"
        "  t2: {model: test/b, in: 5, out: 10, max_out: 10, reasoning: {effort: none}}\n"
        "  t3: {model: test/c, in: 5, out: 10, max_out: 20, reasoning: {max_tokens: 128, enabled: true}}\n"
        "fallbacks: {}\n"
    )
    models = load_models(path)
    assert models.tiers["t1"].reasoning == ReasoningConfig(effort="low")
    assert models.tiers["t2"].reasoning.as_payload() == {"effort": "none"}
    assert models.tiers["t3"].reasoning.as_payload() == {"max_tokens": 128, "enabled": True}


def test_money_rounds_up():
    assert to_micro("0.00000001") == 1
    assert to_micro(Decimal("4.125")) == 4125000
    assert from_micro(250001) == Decimal("0.250001")
    assert format(250001) == "US$0.250001"
    with pytest.raises(ValueError):
        to_micro(0.1)


@pytest.mark.parametrize(("fields", "expected"), [
    ("", (None, False)),
    ("max_tier: t2\nallow_fallback: true\n", ("t2", True)),
    ("max_tier: missing\n", None),
    ("allow_fallback: 'true'\n", None),
])
def test_job_routing_options(tmp_path, fields, expected):
    path = tmp_path / "job.yaml"
    path.write_text(JOB + fields)
    limits = load_limits(CONFIG / "limits.yaml")
    models = load_models(CONFIG / "models.yaml")
    if expected is None:
        with pytest.raises(ConfigError):
            load_job(path, limits, models)
    else:
        job = load_job(path, limits, models)
        assert (job.max_tier, job.allow_fallback) == expected



def test_job_priorities():
    limits = load_limits(CONFIG / "limits.yaml")
    models = load_models(CONFIG / "models.yaml")
    weekly = Path(__file__).resolve().parents[1] / "jobs" / "tai_weekly_tradie_ai_brief.yaml"
    job = load_job(weekly, limits, models)
    assert job.priorities is not None
    assert job.priorities.max_items == 20
    assert job.priorities.per_feed == 40
    assert "ai" in job.priorities.terms
    assert "property management" in job.priorities.terms


@pytest.mark.parametrize("block", [
    "priorities: {max_items: 20}\n",
    "priorities: {max_items: 20, terms: [], per_feed: 10}\n",
    "priorities: {max_items: 20, terms: [ai], extra: 1}\n",
    "priorities: {max_items: 0, terms: [ai]}\n",
])
def test_invalid_job_priorities(tmp_path, block):
    path = tmp_path / "job.yaml"
    path.write_text(JOB + block)
    with pytest.raises(ConfigError):
        load_job(path, load_limits(CONFIG / "limits.yaml"))



def test_allowlist_min_interval():
    from atlas.config import load_allowlist
    groups = load_allowlist(CONFIG / "allowlist.yaml")
    rules = {rule.domain: rule.min_interval_s for rule in groups["tradie_ai"].domains}
    assert rules["architectureau.com"] == 5
    assert rules["masterbuilders.com.au"] == 0


def test_invalid_min_interval(tmp_path):
    from atlas.config import load_allowlist
    path = tmp_path / "allowlist.yaml"
    path.write_text(
        "news:\n  domains: [{domain: example.com, min_interval_s: -1}]\n  feeds: []\n"
    )
    with pytest.raises(ConfigError):
        load_allowlist(path)
