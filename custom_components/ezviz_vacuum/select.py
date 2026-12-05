from __future__ import annotations

from homeassistant.components.select import SelectEntity

from .const import (
    DOMAIN, FAN_MODES, SWEEP_MOP_MAP, SWEEP_MOP_MODES, SWEEP_MOP_REVERSE, WATER_LEVELS,
)
from .entity import EzvizVacuumEntity, PyEzvizError, ezviz_error


async def async_setup_entry(hass, entry, async_add_entities):
    c = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([EzvizCleanMode(c), EzvizFanMode(c), EzvizWaterLevel(c)])


class EzvizCleanMode(EzvizVacuumEntity, SelectEntity):
    _attr_translation_key = "sweep_mop_mode"
    _attr_options = SWEEP_MOP_MODES

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{self._serial}_sweep_mop_mode"

    @property
    def current_option(self):
        raw = self._feature.get("SweeperCleanTask", {}).get("SweepMopMode")
        return SWEEP_MOP_REVERSE.get(raw)

    async def async_select_option(self, option: str) -> None:
        try:
            await self.hass.async_add_executor_job(self.coordinator.api.set_sweep_mop_mode, SWEEP_MOP_MAP[option])
        except PyEzvizError as err:
            raise ezviz_error(err, "zmiana trybu sprzątania") from err
        await self.coordinator.async_request_refresh()


def _std_cfg(feature: dict, api) -> dict:
    """Wpis StdCleanCfg dla aktywnej mapy."""
    cfgs = feature.get("SweeperMapMgr", {}).get("StdCleanCfg", []) or []
    maps = feature.get("SweeperMapMgr", {}).get("MapBasicProperty", []) or []
    used = [m for m in maps if m.get("inUse")]
    map_id = int((used or maps or [{"mapID": 0}])[0]["mapID"])
    return next((x for x in cfgs if x.get("mapID") == map_id), {})


class EzvizFanMode(EzvizVacuumEntity, SelectEntity):
    _attr_options = FAN_MODES
    _attr_translation_key = "fan_mode"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{self._serial}_fan_mode"

    @property
    def current_option(self):
        return _std_cfg(self._feature, self.coordinator.api).get("fanMode")

    async def async_select_option(self, option: str) -> None:
        try:
            await self.hass.async_add_executor_job(self.coordinator.api.set_fan_mode, option)
        except PyEzvizError as err:
            raise ezviz_error(err, "zmiana mocy ssania") from err
        await self.coordinator.async_request_refresh()


class EzvizWaterLevel(EzvizVacuumEntity, SelectEntity):
    _attr_options = WATER_LEVELS
    _attr_translation_key = "water_level"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{self._serial}_water_level"

    @property
    def current_option(self):
        return _std_cfg(self._feature, self.coordinator.api).get("waterQuantity")

    async def async_select_option(self, option: str) -> None:
        try:
            await self.hass.async_add_executor_job(self.coordinator.api.set_water_quantity, option)
        except PyEzvizError as err:
            raise ezviz_error(err, "zmiana ilości wody") from err
        await self.coordinator.async_request_refresh()
