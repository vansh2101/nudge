from datetime import datetime
from zoneinfo import ZoneInfo

from shared.constants import DEFAULT_TIMEZONE


def resolve_date(date: str | None = None) -> str:
    if date:
        return date
    tz = ZoneInfo(DEFAULT_TIMEZONE)
    return datetime.now(tz).strftime("%d-%m-%Y")
