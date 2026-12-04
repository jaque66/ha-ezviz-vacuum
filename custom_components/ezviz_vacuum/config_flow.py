"""Config flow: login EZVIZ -> wybor odkurzacza."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from pyezvizapi.exceptions import PyEzvizError

from .api import EzvizVacuumApi
from .const import CONF_ROOM_NAMES, CONF_SERIAL, CONF_URL, DEFAULT_URL, DOMAIN


class EzvizVacuumConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return EzvizVacuumOptionsFlow()

    def __init__(self) -> None:
        self._data: dict[str, Any] = {}
        self._vacuums: dict[str, str] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            api = EzvizVacuumApi(
                user_input[CONF_EMAIL], user_input[CONF_PASSWORD], user_input[CONF_URL], None
            )
            try:
                self._vacuums = await self.hass.async_add_executor_job(api.list_vacuums)
            except PyEzvizError:
                errors["base"] = "auth"
            else:
                if not self._vacuums:
                    errors["base"] = "no_vacuum"
                else:
                    self._data = dict(user_input)
                    return await self.async_step_device()
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_EMAIL): str,
                vol.Required(CONF_PASSWORD): str,
                vol.Required(CONF_URL, default=DEFAULT_URL): str,
            }),
            errors=errors,
        )

    async def async_step_device(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            serial = user_input[CONF_SERIAL]
            await self.async_set_unique_id(serial)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=self._vacuums[serial], data={**self._data, CONF_SERIAL: serial}
            )
        return self.async_show_form(
            step_id="device",
            data_schema=vol.Schema({vol.Required(CONF_SERIAL): vol.In(self._vacuums)}),
        )


class EzvizVacuumOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current = self.config_entry.options.get(CONF_ROOM_NAMES, "")
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({vol.Optional(CONF_ROOM_NAMES, default=current): str}),
        )
