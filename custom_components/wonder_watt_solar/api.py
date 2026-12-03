"""Reads a Wonder Watt Solar Forecast feed: one forecast a day, kept for as long as the feed says."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import re
from typing import Any

import aiohttp

from .const import FEED_BASE

TOKEN = re.compile(r"^[A-Za-z0-9]{24,32}$")


class FeedError(Exception):
    """The feed couldn't be read. `reason` is a config flow error key."""

    def __init__(self, reason: str, message: str | None = None, retry_after: int | None = None) -> None:
        super().__init__(message or reason)
        self.reason = reason
        self.retry_after = retry_after


def normalise(address: str) -> tuple[str, str]:
    """The feed's full address and its code, from either the address or the code alone."""
    address = address.strip()
    if "://" not in address:
        address = FEED_BASE + address
    token = address.rstrip("/").rsplit("/", 1)[-1]
    if not TOKEN.match(token) or "/api/public/sun/feed/" not in address:
        raise FeedError("invalid_address")
    return address, token


@dataclass
class Fetched:
    data: dict[str, Any]


async def fetch(session: aiohttp.ClientSession, url: str) -> Fetched:
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=30)) as res:
            if res.status == 404:
                raise FeedError("not_found", await _message(res))
            if res.status == 429:
                raise FeedError("too_many", await _message(res), _int(res.headers.get("Retry-After")))
            if res.status != 200:
                raise FeedError("cannot_connect", await _message(res))
            return Fetched(await res.json(content_type=None))
    except (aiohttp.ClientError, TimeoutError) as err:
        raise FeedError("cannot_connect", str(err)) from err


async def _message(res: aiohttp.ClientResponse) -> str | None:
    try:
        return (await res.json(content_type=None)).get("message")
    except Exception:  # noqa: BLE001 - any body that isn't our JSON
        return None


def _int(value: str | None) -> int | None:
    try:
        return int(value) if value else None
    except ValueError:
        return None


def half_hours(data: dict[str, Any]) -> list[tuple[datetime, float]]:
    """Every half hour in the feed, as (start, kWh), oldest first."""
    out = []
    for h in data.get("half_hours") or []:
        start = datetime.fromisoformat(h["start"])
        out.append((start, float(h["kwh"])))
    return out
