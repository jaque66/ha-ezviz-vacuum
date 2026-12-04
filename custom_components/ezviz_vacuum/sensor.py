from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import PERCENTAGE, UnitOfTime

from .const import DOMAIN
from .entity import EzvizVacuumEntity

CONSUMABLES = {
    "EdgeBrushWorkingTime": "edge_brush",
    "RotatingBrushWorkingTime": "main_brush",
    "HepaWorkingTime": "filter",
    "MopWorkingTime": "mop",
    "SensorWorkingTime": "sensors",
}


async def async_setup_entry(hass, entry, async_add_entities):
    c = hass.data[DOMAIN][entry.entry_id]
    entities = [EzvizBattery(c)] + [EzvizConsumable(c, k, v) for k, v in CONSUMABLES.items()]
    async_add_entities(entities)


class EzvizBattery(EzvizVacuumEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{self._serial}_battery"

    @property
    def native_value(self):
        return self._feature.get("PowerMgr", {}).get("SurplusPower")


class EzvizConsumable(EzvizVacuumEntity, SensorEntity):
    """Pozostaly czas pracy czesci eksploatacyjnej (godziny)."""

    _attr_native_unit_of_measurement = UnitOfTime.HOURS
    _attr_entity_registry_enabled_default = True

    def __init__(self, coordinator, prop: str, key: str) -> None:
        super().__init__(coordinator)
        self._prop = prop
        self._attr_unique_id = f"{self._serial}_{key}_remaining"
        self._attr_translation_key = f"{key}_remaining"   # nazwa z translations/*.json

    @property
    def native_value(self):
        return self._feature.get("SweeperConsumable", {}).get(self._prop, {}).get("rest")
