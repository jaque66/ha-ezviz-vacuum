from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode

from .const import DOMAIN
from .entity import EzvizVacuumEntity, PyEzvizError, ezviz_error
from .select import _std_cfg


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([EzvizCleanTimes(hass.data[DOMAIN][entry.entry_id])])


class EzvizCleanTimes(EzvizVacuumEntity, NumberEntity):
    _attr_translation_key = "clean_passes"
    _attr_native_min_value = 1
    _attr_native_max_value = 3
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{self._serial}_clean_times"

    @property
    def native_value(self):
        return _std_cfg(self._feature, self.coordinator.api).get("cleanTimes")

    async def async_set_native_value(self, value: float) -> None:
        try:
            await self.hass.async_add_executor_job(self.coordinator.api.set_clean_times, int(value))
        except PyEzvizError as err:
            raise ezviz_error(err, "zmiana liczby przejść") from err
        await self.coordinator.async_request_refresh()
