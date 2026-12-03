"""Sensors: the three days' totals (with every half hour, in Solcast's shape) and ones that move with the clock."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription
from homeassistant.const import UnitOfEnergy, UnitOfPower
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .api import half_hours
from .const import DOMAIN, NAME
from .coordinator import WonderSunConfigEntry, WonderSunCoordinator

HALF = timedelta(minutes=30)
DAY_ATTRS = ("date", "rating", "best_from", "best_to", "peak_time", "peak_kwh", "detailedForecast")


@dataclass(frozen=True, kw_only=True)
class WonderSunSensorDescription(SensorEntityDescription):
    value: Callable[[dict[str, Any], datetime], Any]
    day: str | None = None  # the feed's day this sensor shows, with its half hours as attributes
    clock: bool = False  # changes with the time of day, not only when the feed does


def _kw_at(data: dict[str, Any], at: datetime) -> float:
    for start, kwh in half_hours(data):
        if start <= at < start + HALF:
            return round(kwh * 2, 3)
    return 0.0


def _kwh_in_hour(data: dict[str, Any], hour: datetime) -> float:
    return round(sum(kwh for start, kwh in half_hours(data) if hour <= start < hour + timedelta(hours=1)), 2)


def _left_today(data: dict[str, Any], now: datetime) -> float:
    today = (data.get("today") or {}).get("date")
    left = 0.0
    for start, kwh in half_hours(data):
        if start.date().isoformat() != today:
            continue
        end = start + HALF
        if end > now:
            left += kwh * min(1.0, (end - max(now, start)) / HALF)
    return round(left, 2)


def _hour(now: datetime) -> datetime:
    return now.replace(minute=0, second=0, microsecond=0)


def _best(data: dict[str, Any], _: datetime) -> str:
    d = data.get("today") or {}
    return f"{d['best_from']} to {d['best_to']}" if d.get("best_from") else "None today"


def _day(key: str) -> Callable[[dict[str, Any], datetime], Any]:
    return lambda data, _: (data.get(key) or {}).get("kwh")


SENSORS: tuple[WonderSunSensorDescription, ...] = (
    WonderSunSensorDescription(key="today", name="Today", day="today", value=_day("today"),
                               device_class=SensorDeviceClass.ENERGY, native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                               suggested_display_precision=1, icon="mdi:solar-power-variant"),
    WonderSunSensorDescription(key="tomorrow", name="Tomorrow", day="tomorrow", value=_day("tomorrow"),
                               device_class=SensorDeviceClass.ENERGY, native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                               suggested_display_precision=1, icon="mdi:solar-power-variant"),
    WonderSunSensorDescription(key="day_3", name="Day 3", day="day_after", value=_day("day_after"),
                               device_class=SensorDeviceClass.ENERGY, native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                               suggested_display_precision=1, icon="mdi:solar-power-variant"),
    WonderSunSensorDescription(key="power_now", name="Power now", clock=True, value=_kw_at,
                               device_class=SensorDeviceClass.POWER, native_unit_of_measurement=UnitOfPower.KILO_WATT,
                               suggested_display_precision=2),
    WonderSunSensorDescription(key="power_next_half_hour", name="Power next half hour", clock=True,
                               value=lambda d, now: _kw_at(d, now + HALF),
                               device_class=SensorDeviceClass.POWER, native_unit_of_measurement=UnitOfPower.KILO_WATT,
                               suggested_display_precision=2),
    WonderSunSensorDescription(key="energy_this_hour", name="Energy this hour", clock=True,
                               value=lambda d, now: _kwh_in_hour(d, _hour(now)),
                               device_class=SensorDeviceClass.ENERGY, native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                               suggested_display_precision=2),
    WonderSunSensorDescription(key="energy_next_hour", name="Energy next hour", clock=True,
                               value=lambda d, now: _kwh_in_hour(d, _hour(now) + timedelta(hours=1)),
                               device_class=SensorDeviceClass.ENERGY, native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                               suggested_display_precision=2),
    WonderSunSensorDescription(key="remaining_today", name="Remaining today", clock=True, value=_left_today,
                               device_class=SensorDeviceClass.ENERGY, native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                               suggested_display_precision=1),
    WonderSunSensorDescription(key="best_hours_today", name="Best hours today", value=_best, icon="mdi:weather-sunny"),
)


async def async_setup_entry(hass: HomeAssistant, entry: WonderSunConfigEntry,
                            async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    async_add_entities(WonderSunSensor(entry.runtime_data, d) for d in SENSORS)


class WonderSunSensor(CoordinatorEntity[WonderSunCoordinator], SensorEntity):
    entity_description: WonderSunSensorDescription
    _attr_has_entity_name = True

    def __init__(self, coordinator: WonderSunCoordinator, description: WonderSunSensorDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.unique_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id or entry.entry_id)}, name=NAME, manufacturer="Wonder Watt",
            model="Solar Forecast", entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://www.wonderwatt.com/solar-forecast/")

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if self.entity_description.clock:
            # Every minute: the half hour and what's left today follow Home Assistant's clock, not the feed.
            self.async_on_remove(async_track_time_change(self.hass, self._tick, second=0))

    @callback
    def _tick(self, _: datetime) -> None:
        self.async_write_ha_state()

    @property
    def attribution(self) -> str | None:
        return (self.coordinator.data or {}).get("attribution")

    @property
    def native_value(self) -> Any:
        if not self.coordinator.data:
            return None
        return self.entity_description.value(self.coordinator.data, dt_util.now())

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        data = self.coordinator.data or {}
        if self.entity_description.day:
            day = data.get(self.entity_description.day) or {}
            return {k: day.get(k) for k in DAY_ATTRS}
        return None
