from __future__ import annotations

import voluptuous as vol
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv, entity_platform
from homeassistant.components.vacuum import (
    StateVacuumEntity, VacuumActivity, VacuumEntityFeature,
)

from .const import (
    CONF_ROOM_NAMES, DOMAIN, TASK_CLEANING, TASK_DOCKED, TASK_PAUSED, TASK_RETURNING,
)
from .entity import EzvizVacuumEntity, PyEzvizError, ezviz_error
from .errors import error_text


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([EzvizVacuum(hass.data[DOMAIN][entry.entry_id], entry)])
    entity_platform.async_get_current_platform().async_register_entity_service(
        "clean_rooms",
        {vol.Required("rooms"): vol.All(cv.ensure_list, [vol.Any(cv.positive_int, cv.string)])},
        "async_clean_rooms",
    )


def parse_room_names(text: str) -> dict[int, str]:
    """'86: Kuchnia, 87: Salon' -> {86: 'Kuchnia', 87: 'Salon'}."""
    out: dict[int, str] = {}
    for part in (text or "").replace(";", ",").replace("\n", ",").split(","):
        if ":" in part:
            rid, name = part.split(":", 1)
            if rid.strip().isdigit() and name.strip():
                out[int(rid.strip())] = name.strip()
    return out


class EzvizVacuum(EzvizVacuumEntity, StateVacuumEntity):
    _attr_name = None
    _attr_supported_features = (
        VacuumEntityFeature.START | VacuumEntityFeature.PAUSE | VacuumEntityFeature.STOP
        | VacuumEntityFeature.RETURN_HOME | VacuumEntityFeature.LOCATE
        | VacuumEntityFeature.STATE
    )

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"{self._serial}_vacuum"

    @property
    def _names(self) -> dict[int, str]:
        return parse_room_names(self._entry.options.get(CONF_ROOM_NAMES, ""))

    @property
    def _room_label(self) -> str:
        return "Pokój" if str(self.hass.config.language).startswith("pl") else "Room"

    @property
    def _room_ids(self) -> list[int]:
        maps = self._feature.get("SweeperMapMgr", {}).get("RoomCustomCleanCfg", [])
        return [int(r["roomID"]) for m in maps for r in m.get("room", [])]

    @property
    def _task(self) -> dict:
        return self._feature.get("SweeperTaskMgr", {}).get("CurrentTask", {}) or {}

    @property
    def activity(self) -> VacuumActivity | None:
        task = self._task
        if task.get("exception"):
            return VacuumActivity.ERROR
        state = task.get("taskState", "")
        if state in TASK_CLEANING:
            return VacuumActivity.CLEANING
        if state in TASK_PAUSED:
            return VacuumActivity.PAUSED
        if state in TASK_RETURNING:
            return VacuumActivity.RETURNING
        if state in TASK_DOCKED or task.get("inCharging"):
            return VacuumActivity.DOCKED
        return VacuumActivity.IDLE

    @property
    def extra_state_attributes(self) -> dict:
        task = self._task
        return {
            "task_state": task.get("taskState"),
            "exception": task.get("exception") or None,
            "error": error_text(task.get("exception"), self.hass.config.language),
            "charging": task.get("inCharging"),
            "rooms": {rid: self._names.get(rid, f"{self._room_label} {rid}") for rid in self._room_ids},
        }

    async def _run(self, func, *args, action: str = "") -> None:
        try:
            await self.hass.async_add_executor_job(func, *args)
        except PyEzvizError as err:
            raise ezviz_error(err, action) from err
        await self.coordinator.async_request_refresh()

    async def async_start(self) -> None:
        # z pauzy wznawiamy, w pozostalych przypadkach start calego domu
        action = "resume" if self.activity == VacuumActivity.PAUSED else "start"
        await self._run(self.coordinator.api.clean, action, action="wznów" if action == "resume" else "start")

    async def async_pause(self) -> None:
        await self._run(self.coordinator.api.clean, "pause", action="pauza")

    async def async_stop(self, **kwargs) -> None:
        await self._run(self.coordinator.api.clean, "stop", action="stop")

    async def async_return_to_base(self, **kwargs) -> None:
        await self._run(self.coordinator.api.recharge, "start", action="powrót do stacji")

    async def async_locate(self, **kwargs) -> None:
        await self._run(self.coordinator.api.locate, action="znajdź")

    async def async_clean_rooms(self, rooms: list) -> None:
        """Przyjmuje numery pokoi albo nazwy z opcji integracji."""
        by_name = {n.lower(): i for i, n in self._names.items()}
        ids: list[int] = []
        for r in rooms:
            if str(r).isdigit():
                ids.append(int(r))
            elif str(r).lower() in by_name:
                ids.append(by_name[str(r).lower()])
            else:
                raise ServiceValidationError(translation_domain=DOMAIN, translation_key="unknown_room", translation_placeholders={"room": str(r)})
        await self._run(self.coordinator.api.clean_rooms, ids, action="sprzątanie pokoi")
