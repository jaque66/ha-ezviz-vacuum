from __future__ import annotations

from homeassistant.components.select import SelectEntity

from .const import DOMAIN, SWEEP_MOP_MODES
from .entity import EzvizVacuumEntity, PyEzvizError, ezviz_error


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([EzvizCleanMode(hass.data[DOMAIN][entry.entry_id])])


class EzvizCleanMode(EzvizVacuumEntity, SelectEntity):
    _attr_translation_key = "cleaning_mode"   # nazwa i opcje z translations/*.json
    _attr_options = SWEEP_MOP_MODES

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{self._serial}_sweep_mop_mode"

    @property
    def current_option(self):
        return self._feature.get("SweeperCleanTask", {}).get("SweepMopMode")

    async def async_select_option(self, option: str) -> None:
        try:
            await self.hass.async_add_executor_job(self.coordinator.api.set_sweep_mop_mode, option)
        except PyEzvizError as err:
            raise ezviz_error(err, "zmiana trybu sprzątania") from err
        await self.coordinator.async_request_refresh()
