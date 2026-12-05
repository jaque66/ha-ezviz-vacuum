"""Kamera robota - migawki przez chmure EZVIZ (bez podgladu na zywo)."""
from __future__ import annotations

import asyncio
import logging
import time

from datetime import timedelta

from homeassistant.components.camera import Camera, CameraEntityFeature
from homeassistant.components.http.auth import async_sign_path
from pyezvizapi.exceptions import PyEzvizError

from .const import DOMAIN
from .live import LIVE_URL
from .entity import EzvizVacuumEntity

_LOGGER = logging.getLogger(__name__)
MIN_INTERVAL = 30  # s - tyle miedzy kolejnymi zdjeciami; w miedzyczasie zwracamy ostatnie


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([EzvizCamera(hass.data[DOMAIN][entry.entry_id])])


class EzvizCamera(EzvizVacuumEntity, Camera):
    _attr_translation_key = "camera"

    @property
    def supported_features(self) -> CameraEntityFeature:
        return CameraEntityFeature.STREAM if self.coordinator.api.cam_key else CameraEntityFeature(0)

    async def stream_source(self) -> str | None:
        """Adres wewnetrznego widoku MPEG-TS (podpisany, wazny krotko)."""
        if not self.coordinator.api.cam_key:
            return None
        entry_id = next(
            (k for k, v in self.hass.data[DOMAIN].items() if v is self.coordinator), None
        )
        if entry_id is None:
            return None
        path = async_sign_path(
            self.hass, LIVE_URL.format(entry_id=entry_id), timedelta(hours=1)
        )
        return f"http://127.0.0.1:{self.hass.http.server_port}{path}"

    def __init__(self, coordinator) -> None:
        EzvizVacuumEntity.__init__(self, coordinator)
        Camera.__init__(self)
        self._attr_unique_id = f"{self._serial}_camera"
        self._last: bytes | None = None
        self._last_at = 0.0
        self._task: asyncio.Task | None = None

    async def async_camera_image(
        self, width: int | None = None, height: int | None = None
    ) -> bytes | None:
        """Zdjecie przez chmure trwa czesto ponad 10 s (limit HA dla camera_proxy). Robimy je w tle,
        niezaleznie od zapytania: gdy nie zdazy w ~8 s, oddajemy ostatnie zdjecie, a nowe bedzie gotowe przy kolejnym odswiezeniu."""
        if self._last is not None and time.monotonic() - self._last_at < MIN_INTERVAL:
            return self._last
        if self._task is None or self._task.done():
            self._task = self.hass.async_create_background_task(self._refresh(), "ezviz_vacuum_snapshot")
        try:
            await asyncio.wait_for(asyncio.shield(self._task), timeout=8)
        except asyncio.TimeoutError:
            pass
        return self._last

    async def _refresh(self) -> None:
        try:
            img = await self.hass.async_add_executor_job(self.coordinator.api.snapshot)
        except PyEzvizError as err:
            # robot uspiony / chwilowo nieosiagalny - zostaje ostatnie zdjecie
            _LOGGER.debug("Zdjecie z kamery robota nieudane: %s", err)
            return
        if img:
            self._last, self._last_at = img, time.monotonic()
