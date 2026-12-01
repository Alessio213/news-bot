import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
_FRAC = re.compile(r"(\.\d{6})\d+")


def parse_ts(value: str) -> datetime:
    """Legge i timestamp di Alpaca (anche con nanosecondi) come datetime con fuso."""
    value = _FRAC.sub(r"\1", value.strip())
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ny_day(dt: datetime) -> str:
    return dt.astimezone(NY).strftime("%Y-%m-%d")


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
