from __future__ import annotations

import re

from homeassistant.exceptions import HomeAssistantError
from pyezvizapi.exceptions import PyEzvizError

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import EzvizVacuumCoordinator
from .const import DOMAIN


class EzvizVacuumEntity(CoordinatorEntity[EzvizVacuumCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: EzvizVacuumCoordinator) -> None:
        super().__init__(coordinator)
        self._serial = coordinator.api.serial

    @property
    def device_info(self) -> DeviceInfo:
        info = (self.coordinator.data or {}).get("info", {})
        return DeviceInfo(
            identifiers={(DOMAIN, self._serial)},
            name=info.get("name") or "EZVIZ RS2",
            manufacturer="EZVIZ",
            model=info.get("deviceType") or "RS2",
            sw_version=info.get("version"),
        )

    @property
    def _feature(self) -> dict:
        return (self.coordinator.data or {}).get("feature", {})


def ezviz_error(err: Exception, action: str) -> HomeAssistantError:
    """Blad chmury EZVIZ -> komunikat z tlumaczeniem (translations/*.json, sekcja exceptions)."""
    m = re.search(r"code=(\d+)", str(err))
    if m:
        return HomeAssistantError(translation_domain="ezviz_vacuum", translation_key="command_rejected",
                                  translation_placeholders={"action": action, "code": m.group(1)})
    return HomeAssistantError(translation_domain="ezviz_vacuum", translation_key="command_failed",
                              translation_placeholders={"action": action, "error": str(err)})


__all__ = ["EzvizVacuumEntity", "ezviz_error", "PyEzvizError"]
