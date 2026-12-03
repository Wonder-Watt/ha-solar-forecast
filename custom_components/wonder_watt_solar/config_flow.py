"""Set-up: paste the feed address from your Solar Forecast page. "New address" there: Reconfigure here."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import FeedError, fetch, normalise
from .const import CONF_FEED_URL, DOMAIN, FEED_BASE, NAME

SCHEMA = vol.Schema({vol.Required(CONF_FEED_URL): str})
PLACEHOLDERS = {"example": FEED_BASE}


class WonderSunConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def _check(self, user_input: dict[str, Any], errors: dict[str, str]) -> tuple[str, str, dict[str, Any]] | None:
        try:
            url, token = normalise(user_input[CONF_FEED_URL])
            got = await fetch(async_get_clientsession(self.hass), url)
        except FeedError as err:
            errors["base"] = err.reason
            return None
        return url, token, got.data

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None and (ok := await self._check(user_input, errors)):
            url, token, data = ok
            await self.async_set_unique_id(token)
            self._abort_if_unique_id_configured()
            title = f"{NAME} ({data['place']})" if data.get("place") else NAME
            return self.async_create_entry(title=title, data={CONF_FEED_URL: url})
        return self.async_show_form(step_id="user", data_schema=SCHEMA, errors=errors, description_placeholders=PLACEHOLDERS)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None and (ok := await self._check(user_input, errors)):
            url, token, _ = ok
            # A new address for the same forecast: the sensors keep their names and history.
            return self.async_update_reload_and_abort(entry, data_updates={CONF_FEED_URL: url})
        return self.async_show_form(step_id="reconfigure", data_schema=SCHEMA, errors=errors, description_placeholders=PLACEHOLDERS)
