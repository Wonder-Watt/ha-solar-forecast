"""Fetches the feed once a day, at 6am where the panels are: the day's forecast, ready for the day ahead."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
import random
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import FeedError, fetch
from .const import CONF_FEED_URL, DOMAIN, REFRESH_HOUR

_LOGGER = logging.getLogger(__name__)
RETRY = timedelta(hours=1)

type WonderSunConfigEntry = ConfigEntry[WonderSunCoordinator]


class WonderSunCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    config_entry: WonderSunConfigEntry

    def __init__(self, hass: HomeAssistant, entry: WonderSunConfigEntry) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=RETRY)
        self._session = async_get_clientsession(hass)
        # A few minutes past the hour, the same every day for this home, so every home doesn't ask at 6:00 on the dot.
        self._minute = random.randint(1, 10)

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            got = await fetch(self._session, self.config_entry.data[CONF_FEED_URL])
        except FeedError as err:
            # Turned away for asking too often: wait as long as the feed says. Otherwise try again in an hour.
            self.update_interval = timedelta(seconds=err.retry_after) if err.retry_after else RETRY
            raise UpdateFailed(str(err)) from err
        nxt = self._next_morning(got.data.get("timezone"))
        self.update_interval = max(timedelta(minutes=1), nxt - dt_util.now())
        _LOGGER.debug("Wonder Watt solar forecast fetched; next at %s", nxt.isoformat())
        return got.data

    def _next_morning(self, timezone: str | None) -> datetime:
        """The next 6am in the panels' time zone (the feed's), or Home Assistant's own if the feed doesn't say."""
        tz = (dt_util.get_time_zone(timezone) if timezone else None) or dt_util.get_default_time_zone()
        now = dt_util.now(tz)
        at = now.replace(hour=REFRESH_HOUR, minute=self._minute, second=0, microsecond=0)
        return at if at > now else at + timedelta(days=1)
