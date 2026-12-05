"""EZVIZ Robot Vacuum (RS2) - integracja chmurowa."""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from pyezvizapi.exceptions import (
    AuthTestResultFailed, EzvizAuthTokenExpired, EzvizLoginError, InvalidURL, PyEzvizError,
)

from .api import EzvizVacuumApi
from .const import (
    CONF_CAM_KEY, CONF_LIVE_SUBSTREAM, CONF_SERIAL, CONF_URL, DOMAIN, SCAN_INTERVAL_SECONDS,
)
from .live import EzvizLiveView

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.VACUUM, Platform.SENSOR, Platform.SELECT, Platform.NUMBER, Platform.CAMERA]


class EzvizVacuumCoordinator(DataUpdateCoordinator):
    def __init__(self, hass: HomeAssistant, api: EzvizVacuumApi) -> None:
        super().__init__(
            hass, _LOGGER, name=DOMAIN,
            update_interval=timedelta(seconds=SCAN_INTERVAL_SECONDS),
        )
        self.api = api

    async def _async_update_data(self):
        try:
            return await self.hass.async_add_executor_job(self.api.fetch_state)
        except (AuthTestResultFailed, EzvizAuthTokenExpired, EzvizLoginError, InvalidURL) as err:
            raise ConfigEntryAuthFailed(translation_domain=DOMAIN, translation_key="auth_failed") from err
        except PyEzvizError as err:
            raise UpdateFailed(translation_domain=DOMAIN, translation_key="update_failed", translation_placeholders={"error": str(err)}) from err


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    api = EzvizVacuumApi(
        entry.data[CONF_EMAIL], entry.data[CONF_PASSWORD],
        entry.data[CONF_URL], entry.data[CONF_SERIAL],
        cam_key=entry.data.get(CONF_CAM_KEY),
        substream=bool(entry.options.get(CONF_LIVE_SUBSTREAM, False)),
    )
    coordinator = EzvizVacuumCoordinator(hass, api)
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    if not hass.data[DOMAIN].get("_view"):
        hass.http.register_view(EzvizLiveView(hass))
        hass.data[DOMAIN]["_view"] = True
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def _reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return ok
