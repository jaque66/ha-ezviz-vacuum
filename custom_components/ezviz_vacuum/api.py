"""Cienka, synchroniczna warstwa nad pyezvizapi dla odkurzacza RS2."""
from __future__ import annotations

import io
import logging
from typing import Any

from pyezvizapi import EzvizClient
from pyezvizapi.exceptions import PyEzvizError

from .const import LOCAL_INDEX, RESOURCE

_LOGGER = logging.getLogger(__name__)


class EzvizVacuumApi:
    """Operacje blokujace - wolac przez hass.async_add_executor_job."""

    def __init__(
        self, email: str, password: str, url: str, serial: str | None,
        cam_key: str | None = None, substream: bool = False,
    ) -> None:
        self._email, self._password, self._url = email, password, url
        self.serial = serial
        self.cam_key = cam_key
        self.substream = substream
        self.client = EzvizClient(email, password, url)
        self._logged_in = False

    def login(self) -> None:
        self.client.login()
        self._logged_in = True

    def _ensure(self) -> None:
        if not self._logged_in:
            self.login()

    def list_vacuums(self) -> dict[str, str]:
        """Zwraca {serial: nazwa} dla urzadzen kategorii SweepingRobot."""
        self._ensure()
        page = self.client.get_page_list()
        found: dict[str, str] = {}
        for dev in page.get("deviceInfos", []) or []:
            if dev.get("deviceCategory") == RESOURCE:
                found[dev["deviceSerial"]] = dev.get("name") or dev["deviceSerial"]
        return found

    def fetch_state(self) -> dict[str, Any]:
        """Jedno zapytanie pagelist -> slownik domen SweepingRobot + info o urzadzeniu."""
        self._ensure()
        try:
            page = self.client.get_page_list()
        except PyEzvizError:
            self.login()
            page = self.client.get_page_list()
        info = next(
            (d for d in page.get("deviceInfos", []) if d.get("deviceSerial") == self.serial),
            {},
        )
        feature = (
            (page.get("FEATURE_INFO", {}).get(self.serial, {}) or {})
            .get("0", {})
            .get(RESOURCE, {})
        )
        return {"info": info, "feature": feature}

    # --- komendy -----------------------------------------------------------
    def _action(self, domain: str, action: str, value: Any) -> None:
        self._ensure()
        self.client.set_iot_action(
            self.serial, RESOURCE, LOCAL_INDEX, domain, action, {"value": value}
        )

    def clean(self, action: str) -> None:
        """action: start | pause | resume | stop."""
        try:
            self._action(
                "SweeperCleanTask", "CleanCtrl", {"action": action, "source": "mobile"}
            )
        except PyEzvizError as err:
            _LOGGER.debug("CleanCtrl nieudane (%s), probuje CleanControl", err)
            self._action("SweeperCleanTask", "CleanControl", action)

    def recharge(self, action: str = "start") -> None:
        try:
            self._action(
                "SweeperTaskMgr", "RechargeCtrl", {"action": action, "source": "mobile"}
            )
        except PyEzvizError as err:
            _LOGGER.debug("RechargeCtrl nieudane (%s), probuje RechargeControl", err)
            self._action("SweeperTaskMgr", "RechargeControl", action)

    def locate(self) -> None:
        self._action("SweeperMgr", "LookForSweeper", {})

    def set_sweep_mop_mode(self, mode: str) -> None:
        self._ensure()
        self.client.set_iot_feature(
            self.serial, RESOURCE, LOCAL_INDEX, "SweeperCleanTask", "SweepMopMode",
            {"value": mode},
        )

    def clean_rooms(self, room_ids: list[int], map_id: int | None = None) -> None:
        """Sprzatanie wybranych pokoi (StartRegionClean)."""
        if map_id is None:
            feature = self.fetch_state()["feature"]
            maps = feature.get("SweeperMapMgr", {}).get("MapBasicProperty", [])
            used = [m for m in maps if m.get("inUse")]
            chosen = (used or maps or [{"mapID": 0}])[0]
            map_id = chosen["mapID"]
        region = [{"regionType": "room", "roomID": int(r)} for r in room_ids]
        self._action(
            "SweeperCleanTask", "StartRegionClean", {"mapID": map_id, "region": region}
        )

    def _active_map_id(self, feature: dict | None = None) -> int:
        if feature is None:
            feature = self.fetch_state()["feature"]
        maps = feature.get("SweeperMapMgr", {}).get("MapBasicProperty", [])
        used = [m for m in maps if m.get("inUse")]
        return int((used or maps or [{"mapID": 0}])[0]["mapID"])

    def set_fan_mode(self, mode: str) -> None:
        """quiet | normal | strong | super (ustawienie standardowego sprzatania)."""
        self._action(
            "SweeperMapMgr", "SetFanModeOfStdClean",
            {"mapID": self._active_map_id(), "fanMode": mode},
        )

    def set_water_quantity(self, level: str) -> None:
        """low | middle | high."""
        self._action(
            "SweeperMapMgr", "SetWaterQuantityOfStdClean",
            {"mapID": self._active_map_id(), "waterQuantity": level},
        )

    def set_clean_times(self, times: int) -> None:
        """Liczba przejsc (standardowe sprzatanie)."""
        self._action(
            "SweeperMapMgr", "SetCleanTimesOfStdClean",
            {"mapID": self._active_map_id(), "cleanTimes": int(times)},
        )

    def snapshot(self) -> bytes:
        """Zdjecie z kamery robota (capture + pobranie, jak polecenie `save image`)."""
        self._ensure()
        buf = io.BytesIO()
        self.client.save_image(self.serial, buf, channel=1)
        return buf.getvalue()

    def fetch_cam_key(self, code: str | None = None) -> str:
        """Klucz obrazu kamery. Bez kodu serwer wysyla mail z kodem (EzvizAuthVerificationCode)."""
        self._ensure()
        key = self.client.get_cam_key(self.serial, code)
        return str(key)

    def open_live(self, ffmpeg_path: str):
        """Otwiera strumien MPEG-TS na zywo (blokujacy odczyt: .read(), .close())."""
        from pyezvizapi.streaming.capture import AutoClipSource
        from pyezvizapi.streaming.live import open_live_mpegts_stream

        self._ensure()
        return open_live_mpegts_stream(
            self.client, self.serial, channel=1, ffmpeg_path=ffmpeg_path,
            source=AutoClipSource(mode="cloud", timeout=20.0),
            media_key=self.cam_key,
            cloud_stream_index=2 if self.substream else 1,
        )
