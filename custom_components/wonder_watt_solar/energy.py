"""The forecast line in Home Assistant's Energy dashboard (Settings > Dashboards > Energy > Solar production)."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .api import half_hours
from .const import DOMAIN


async def async_get_solar_forecast(hass: HomeAssistant, config_entry_id: str) -> dict[str, Any] | None:
    """Watt hours per hour, keyed by the hour's start: the shape the Energy dashboard reads."""
    entry = hass.config_entries.async_get_entry(config_entry_id)
    if entry is None or entry.domain != DOMAIN or not hasattr(entry, "runtime_data") or not entry.runtime_data.data:
        return None
    hours: dict[str, float] = {}
    for start, kwh in half_hours(entry.runtime_data.data):
        key = start.replace(minute=0).isoformat()
        hours[key] = hours.get(key, 0) + kwh * 1000
    return {"wh_hours": {k: round(v) for k, v in hours.items()}}
