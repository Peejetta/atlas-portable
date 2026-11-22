"""Strict YAML loaders for the MVP configuration."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

from .money import MICRO_PER_USD
from .netsafe import DomainRule, UnsafeAddress, validate_url


class ConfigError(ValueError):
    pass


class _Loader(yaml.SafeLoader):
    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict:
        mapping = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in mapping:
                raise ConfigError("mapping keys must be unique strings")
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


_Loader.add_constructor(
    "tag:yaml.org,2002:float",
    lambda loader, node: Decimal(loader.construct_scalar(node).replace("_", "")),
)


@dataclass(frozen=True)
class Limits:
    per_run_micro: int
    per_day_micro: int
    per_month_micro: int


# OpenRouter unified `reasoning` parameter. Source:
# https://openrouter.ai/docs/guides/best-practices/reasoning-tokens
# effort "low" uses about 20% of max_tokens for reasoning, leaving the rest
# for the visible answer. "none" or enabled=false disables reasoning where
# the model allows it. effort and max_tokens are mutually exclusive.
REASONING_EFFORTS = frozenset({"max", "xhigh", "high", "medium", "low", "minimal", "none"})


@dataclass(frozen=True)
class ReasoningConfig:
    effort: str | None = None
    max_tokens: int | None = None
    enabled: bool | None = None
    exclude: bool | None = None

    def as_payload(self) -> dict[str, object]:
        payload: dict[str, object] = {}
        if self.effort is not None:
            payload["effort"] = self.effort
        if self.max_tokens is not None:
            payload["max_tokens"] = self.max_tokens
        if self.enabled is not None:
            payload["enabled"] = self.enabled
        if self.exclude is not None:
            payload["exclude"] = self.exclude
        return payload


DEFAULT_REASONING = ReasoningConfig(effort="low")


@dataclass(frozen=True)
class ModelTier:
    model: str
    price_in_micro: int
    price_out_micro: int
    max_out: int
    manual_only: bool = False
    reasoning: ReasoningConfig = DEFAULT_REASONING


@dataclass(frozen=True)
class Models:
    tiers: dict[str, ModelTier]
    fallbacks: dict[str, str]


@dataclass(frozen=True)
class Step:
    id: str
    tier: str
    tools: tuple[str, ...]
    sources: tuple[str, ...]
    prompt: str | None


@dataclass(frozen=True)
class Priorities:
    max_items: int
    terms: tuple[str, ...]
    per_feed: int = 40


@dataclass(frozen=True)
class Job:
    name: str
    schedule: str
    tier: str
    steps: tuple[Step, ...]
    output_type: str
    output_path: str
    per_run_micro: int
    max_tool_calls: int
    max_fetch_bytes: int
    external_actions: str
    max_tier: str | None = None
    allow_fallback: bool = False
    priorities: Priorities | None = None


def _read(path: str | Path) -> Any:
    try:
        return yaml.load(Path(path).read_text(encoding="utf-8"), Loader=_Loader)
    except (OSError, UnicodeError, yaml.YAMLError, InvalidOperation) as exc:
        raise ConfigError(f"cannot load {path}: {exc}") from exc


def _mapping(value: Any, where: str, required: str = "", optional: str = "") -> dict:
    if not isinstance(value, dict):
        raise ConfigError(f"{where} must be a mapping")
    missing = set(required.split()) - value.keys()
    unknown = value.keys() - set((required + " " + optional).split())
    if missing or unknown:
        raise ConfigError(f"{where}: missing keys {sorted(missing)}, unknown keys {sorted(unknown)}")
    return value


def _named_mapping(value: Any, where: str) -> dict:
    if not isinstance(value, dict):
        raise ConfigError(f"{where} must be a mapping")
    return value


def _string(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{field} must be a nonempty string")
    return value


def _strings(value: Any, field: str) -> tuple[str, ...]:
    if not isinstance(value, list):
        raise ConfigError(f"{field} must be a list")
    return tuple(_string(item, field) for item in value)


def _integer(value: Any, field: str, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise ConfigError(f"{field} must be an integer >= {minimum}")
    return value


def _cap(value: Any, field: str) -> int:
    if type(value) not in (int, Decimal) or not Decimal(value).is_finite() or value < 0:
        raise ConfigError(f"{field} must be a nonnegative USD amount")
    micro = Fraction(value) * MICRO_PER_USD
    if micro.denominator != 1:
        raise ConfigError(f"{field} must be a whole number of micro-dollars")
    return micro.numerator


def load_limits(path: str | Path) -> Limits:
    fields = "per_run_usd per_day_usd per_month_usd"
    data = _mapping(_read(path), "limits", fields)
    return Limits(*(_cap(data[field], field) for field in fields.split()))


def load_models(path: str | Path) -> Models:
    data = _mapping(_read(path), "models", "tiers fallbacks")
    tiers = {}
    for name, raw in _named_mapping(data["tiers"], "tiers").items():
        _string(name, "tier name")
        row = _mapping(raw, name, "model in out max_out", "manual_only reasoning")
        manual = row.get("manual_only", False)
        if type(manual) is not bool:
            raise ConfigError("manual_only must be a boolean")
        reasoning = _reasoning(row["reasoning"], name) if "reasoning" in row else DEFAULT_REASONING
        tiers[name] = ModelTier(
            _string(row["model"], "model"),
            _integer(row["in"], "in"),
            _integer(row["out"], "out"),
            _integer(row["max_out"], "max_out", 1),
            manual,
            reasoning,
        )
    if not tiers:
        raise ConfigError("at least one model tier is required")
    fallbacks = _named_mapping(data["fallbacks"], "fallbacks")
    for source, target in fallbacks.items():
        if source not in tiers or _string(target, "fallback tier") not in tiers or source == target:
            raise ConfigError(f"invalid fallback for {source}")
    return Models(tiers, fallbacks)


def _reasoning(value: Any, where: str) -> ReasoningConfig:
    row = _mapping(value, f"{where}.reasoning", "", "effort max_tokens enabled exclude")
    if "effort" in row and "max_tokens" in row:
        raise ConfigError("reasoning.effort and reasoning.max_tokens cannot both be set")
    if not any(field in row for field in ("effort", "max_tokens", "enabled")):
        raise ConfigError(f"{where}.reasoning must set effort, max_tokens or enabled")
    effort = row.get("effort")
    if "effort" in row and effort not in REASONING_EFFORTS:
        raise ConfigError("reasoning.effort is invalid")
    max_tokens = _integer(row["max_tokens"], "reasoning.max_tokens", 1) if "max_tokens" in row else None
    for flag in ("enabled", "exclude"):
        if flag in row and type(row[flag]) is not bool:
            raise ConfigError(f"reasoning.{flag} must be a boolean")
    return ReasoningConfig(
        effort if "effort" in row else None,
        max_tokens,
        row.get("enabled") if "enabled" in row else None,
        row.get("exclude") if "exclude" in row else None,
    )


def load_job(path: str | Path, limits: Limits, models: Models | None = None) -> Job:
    data = _mapping(
        _read(path), "job", "name schedule tier steps output limits approval",
        "max_tier allow_fallback priorities",
    )
    tier = _string(data["tier"], "tier")
    if not isinstance(data["steps"], list) or not data["steps"]:
        raise ConfigError("steps must be a nonempty list")
    steps = []
    for raw in data["steps"]:
        row = _mapping(raw, "step", "id", "tier tools sources prompt")
        steps.append(Step(
            _string(row["id"], "step id"),
            _string(row.get("tier", tier), "step tier"),
            _strings(row.get("tools", []), "tools"),
            _strings(row.get("sources", []), "sources"),
            _string(row["prompt"], "prompt") if "prompt" in row else None,
        ))
    if len({step.id for step in steps}) != len(steps):
        raise ConfigError("step ids must be unique")
    if models is not None and any(name not in models.tiers for name in (tier, *(s.tier for s in steps))):
        raise ConfigError("unknown job or step tier")
    output = _mapping(data["output"], "output", "type path")
    caps = _mapping(data["limits"], "job limits", "max_tool_calls max_fetch_bytes", "per_run_usd")
    approval = _mapping(data["approval"], "approval", "external_actions")
    if output["type"] != "markdown" or approval["external_actions"] not in ("require", "none"):
        raise ConfigError("MVP jobs require markdown output and a valid external-action policy")
    cap = _cap(caps["per_run_usd"], "per_run_usd") if "per_run_usd" in caps else limits.per_run_micro
    if cap > limits.per_run_micro:
        raise ConfigError("job per_run_usd exceeds global per-run cap")
    max_tier = _string(data["max_tier"], "max_tier") if "max_tier" in data else None
    if models is not None and max_tier is not None and max_tier not in models.tiers:
        raise ConfigError("unknown max_tier")
    allow_fallback = data.get("allow_fallback", False)
    if type(allow_fallback) is not bool:
        raise ConfigError("allow_fallback must be a boolean")
    priorities = _priorities(data["priorities"]) if "priorities" in data else None
    return Job(
        _string(data["name"], "name"), _string(data["schedule"], "schedule"),
        tier, tuple(steps), output["type"], _string(output["path"], "output path"),
        cap, _integer(caps["max_tool_calls"], "max_tool_calls"),
        _integer(caps["max_fetch_bytes"], "max_fetch_bytes"), approval["external_actions"],
        max_tier, allow_fallback, priorities,
    )


def _priorities(raw: object) -> Priorities:
    data = _mapping(raw, "priorities", "max_items terms", "per_feed")
    if not isinstance(data["terms"], list) or not data["terms"]:
        raise ConfigError("priorities.terms must be a nonempty list")
    terms = tuple(_string(term, "priority term") for term in data["terms"])
    per_feed = _integer(data["per_feed"], "per_feed", 1) if "per_feed" in data else 40
    return Priorities(_integer(data["max_items"], "max_items", 1), terms, per_feed)


@dataclass(frozen=True)
class SourceGroup:
    domains: tuple[DomainRule, ...]
    feeds: tuple[str, ...]


def load_allowlist(path: str | Path) -> dict[str, SourceGroup]:
    groups = {}
    for name, raw in _named_mapping(_read(path), "allowlist").items():
        group = _mapping(raw, name, "domains feeds")
        if not isinstance(group["domains"], list):
            raise ConfigError("domains must be a list")
        rules = []
        try:
            for entry in group["domains"]:
                if isinstance(entry, str):
                    rules.append(DomainRule(entry))
                    continue
                row = _mapping(entry, "domain", "domain", "include_subdomains ports min_interval_s")
                subdomains = row.get("include_subdomains", False)
                ports = row.get("ports", [443])
                interval = row.get("min_interval_s", 0)
                if type(subdomains) is not bool or not isinstance(ports, list) or not ports:
                    raise ConfigError("invalid domain options")
                if any(_integer(port, "port", 1) > 65535 for port in ports):
                    raise ConfigError("port exceeds 65535")
                if type(interval) not in (int, float) or not 0 <= interval < float("inf"):
                    raise ConfigError("invalid min_interval_s")
                rules.append(DomainRule(
                    _string(row["domain"], "domain"), subdomains, tuple(ports), float(interval),
                ))
            feeds = tuple(
                validate_url(feed, rules).geturl() for feed in _strings(group["feeds"], "feeds")
            )
        except UnsafeAddress as exc:
            raise ConfigError(f"invalid allowlist in {name}: {exc}") from None
        groups[name] = SourceGroup(tuple(rules), feeds)
    return groups
