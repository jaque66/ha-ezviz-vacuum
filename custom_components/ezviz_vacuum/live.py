"""Widok HTTP, ktory przekazuje strumien MPEG-TS z robota do HA (stream/ffmpeg)."""
from __future__ import annotations

import asyncio
import logging

from aiohttp import web
from homeassistant.components.ffmpeg import get_ffmpeg_manager
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
LIVE_URL = "/api/ezviz_vacuum/live/{entry_id}"
CHUNK = 65536


class EzvizLiveView(HomeAssistantView):
    """Dostep tylko przez podpisany adres (async_sign_path) albo token HA."""

    url = LIVE_URL
    name = "api:ezviz_vacuum:live"
    requires_auth = True

    def __init__(self, hass: HomeAssistant) -> None:
        self._hass = hass
        self._busy: set[str] = set()  # jedno polaczenie na robota

    async def get(self, request: web.Request, entry_id: str) -> web.StreamResponse:
        hass = self._hass
        coordinator = hass.data.get(DOMAIN, {}).get(entry_id)
        if coordinator is None or not coordinator.api.cam_key:
            return web.Response(status=404)
        if entry_id in self._busy:
            return web.Response(status=503, text="Podglad juz otwarty")
        self._busy.add(entry_id)
        stream = None
        try:
            ffmpeg = get_ffmpeg_manager(hass).binary
            stream = await hass.async_add_executor_job(coordinator.api.open_live, ffmpeg)
            resp = web.StreamResponse(headers={"Content-Type": "video/mp2t"})
            await resp.prepare(request)
            while True:
                chunk = await hass.async_add_executor_job(stream.read, CHUNK)
                if not chunk:
                    break
                await resp.write(chunk)
            return resp
        except (ConnectionResetError, asyncio.CancelledError):
            raise
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Podglad na zywo przerwany: %s", err)
            return web.Response(status=502)
        finally:
            self._busy.discard(entry_id)
            if stream is not None:
                await hass.async_add_executor_job(stream.close)
