"""IANA calendar-day scheduling. Local clock time, not a fixed hour count."""

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo


class TimeError(ValueError):
    pass


def parse_aware(value: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise TimeError("missing_timestamp")
    try:
        dt = datetime.fromisoformat(value)
    except ValueError as exc:
        raise TimeError("invalid_timestamp") from exc
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise TimeError("naive_timestamp")
    return dt


def require_zone(name: str) -> ZoneInfo:
    if not isinstance(name, str) or not name.strip() or name.strip().upper() in {"UTC", "Z", "GMT"} and "/" not in name:
        # An offset-only or missing zone is not an IANA tenant zone.
        if not isinstance(name, str) or "/" not in name:
            raise TimeError("missing_timezone")
    try:
        return ZoneInfo(name)
    except Exception as exc:
        raise TimeError("invalid_timezone") from exc


def _clock(dt: datetime, zone: ZoneInfo) -> time:
    local = dt.astimezone(zone)
    return time(local.hour, local.minute, local.second)


def add_calendar_days(anchor: datetime, days: int, zone: ZoneInfo) -> datetime:
    """Same local clock time N calendar days later, in `zone` (handles DST)."""
    if anchor.tzinfo is None:
        raise TimeError("naive_timestamp")
    local = anchor.astimezone(zone)
    target = local.date() + timedelta(days=days)
    return datetime.combine(target, _clock(anchor, zone), tzinfo=zone)


def _as_time(pair) -> time:
    return time(pair[0], pair[1])


def is_business_moment(dt: datetime, zone: ZoneInfo, holidays: set, open_hm, close_hm) -> bool:
    local = dt.astimezone(zone)
    if local.weekday() >= 5 or local.date() in holidays:
        return False
    t = local.timetz().replace(tzinfo=None)
    return _as_time(open_hm) <= t < _as_time(close_hm)


def next_permitted(dt: datetime, zone: ZoneInfo, holidays: set, open_hm, close_hm) -> datetime:
    """Move a due instant into Mon–Fri open hours, skipping configured holidays.

    Day-7 is aligned from its own anchor date. Callers must not pass a shifted day-3.
    """
    local = dt.astimezone(zone)
    open_t = _as_time(open_hm)
    if is_business_moment(local, zone, holidays, open_hm, close_hm):
        return local
    if local.weekday() < 5 and local.date() not in holidays and local.timetz().replace(tzinfo=None) < open_t:
        return datetime.combine(local.date(), open_t, tzinfo=zone)
    day = local.date() + timedelta(days=1)
    while day.weekday() >= 5 or day in holidays:
        day += timedelta(days=1)
    return datetime.combine(day, open_t, tzinfo=zone)


def business_opening(now: datetime, zone: ZoneInfo, holidays: set, open_hm):
    """Opening of the local business day containing `now`, or None on a closed day."""
    local = now.astimezone(zone)
    if local.weekday() >= 5 or local.date() in holidays:
        return None
    return datetime.combine(local.date(), _as_time(open_hm), tzinfo=zone)


def iso(dt: datetime, zone: ZoneInfo) -> str:
    return dt.astimezone(zone).isoformat(timespec="seconds")
