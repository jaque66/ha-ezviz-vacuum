"""Config flow: login EZVIZ -> wybor odkurzacza."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from pyezvizapi.exceptions import EzvizAuthVerificationCode, PyEzvizError

from .api import EzvizVacuumApi
from .const import (
    CONF_CAM_KEY, CONF_LIVE_SUBSTREAM, CONF_ROOM_NAMES, CONF_SERIAL, CONF_URL, DEFAULT_URL, DOMAIN,
)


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
    """Nazwy pokoi, podstrumien oraz jednorazowe pobranie klucza do podgladu na zywo."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        entry = self.config_entry
        if user_input is not None:
            code = (user_input.get("verification_code") or "").strip()
            send_code = bool(user_input.get("send_code"))
            if code or send_code:
                api = self.hass.data[DOMAIN][entry.entry_id].api
                try:
                    key = await self.hass.async_add_executor_job(
                        api.fetch_cam_key, code or None
                    )
                except EzvizAuthVerificationCode:
                    errors["base"] = "code_sent" if not code else "bad_code"
                except PyEzvizError:
                    errors["base"] = "key_failed"
                else:
                    api.cam_key = key
                    self.hass.config_entries.async_update_entry(
                        entry, data={**entry.data, CONF_CAM_KEY: key}
                    )
            if not errors:
                return self.async_create_entry(
                    data={
                        CONF_ROOM_NAMES: user_input.get(CONF_ROOM_NAMES, ""),
                        CONF_LIVE_SUBSTREAM: bool(user_input.get(CONF_LIVE_SUBSTREAM)),
                    }
                )
        opts = entry.options
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Optional(CONF_ROOM_NAMES, default=opts.get(CONF_ROOM_NAMES, "")): str,
                vol.Optional(CONF_LIVE_SUBSTREAM, default=opts.get(CONF_LIVE_SUBSTREAM, False)): bool,
                vol.Optional("send_code", default=False): bool,
                vol.Optional("verification_code", default=""): str,
            }),
            errors=errors,
            description_placeholders={
                "key_status": "✓" if entry.data.get(CONF_CAM_KEY) else "✗"
            },
        )
