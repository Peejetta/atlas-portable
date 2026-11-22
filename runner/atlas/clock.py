"""Australia/Brisbane calendar helpers with an injectable clock."""

from datetime import UTC, datetime
from typing import Protocol
from zoneinfo import ZoneInfo
import time

BRISBANE = ZoneInfo("Australia/Brisbane")


class Clock(Protocol):
    def now(self) -> datetime: ...

    def sleep(self, seconds: float) -> None: ...


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(UTC)

    def sleep(self, seconds: float) -> None:
        if seconds > 0:
            time.sleep(seconds)


def brisbane_day_key(now: datetime) -> str:
    return now.astimezone(BRISBANE).date().isoformat()


def brisbane_month_key(now: datetime) -> str:
    return brisbane_day_key(now)[:7]
