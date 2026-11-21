"""Clock and calendar keys for the runner."""

from datetime import UTC, datetime
from typing import Protocol
from zoneinfo import ZoneInfo

BRISBANE = ZoneInfo("Australia/Brisbane")


class Clock(Protocol):
    def now(self) -> datetime: ...


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(UTC)


def brisbane_day_key(now: datetime) -> str:
    return now.astimezone(BRISBANE).date().isoformat()


def brisbane_month_key(now: datetime) -> str:
    return brisbane_day_key(now)[:7]
