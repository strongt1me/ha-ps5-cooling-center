"""Data update coordinator for the PS5 Cooling and System Center integration."""
from __future__ import annotations

import asyncio
import logging
import time
from datetime import timedelta
from typing import Any

from aiohttp import ClientError
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from . import ddp
from .const import (
    MIN_DRIVE_APP_VERSION,
    MIN_SAVES_AUTO_APP_VERSION,
    MIN_UPDATE_APP_VERSION,
    POWER_STANDBY,
    PROBE_DRIVE,
    SLOW_SOURCES,
    STATUS_PATH,
    UPDATE_ACTIVE_STATES,
)

_LOGGER = logging.getLogger(__name__)

REQUEST_TIMEOUT_S = 8


class Ps5CoolingCenterClient:
    """Thin client for the PS5 Cooling and System Center's local HTTP API."""

    def __init__(self, hass: HomeAssistant, host: str, port: int) -> None:
        self._session = async_get_clientsession(hass)
        self.host = host
        self._base = f"http://{host}:{port}"

    async def async_get(self, path: str) -> dict[str, Any]:
        async with asyncio.timeout(REQUEST_TIMEOUT_S):
            response = await self._session.get(self._base + path)
            response.raise_for_status()
            return await response.json()

    async def async_get_bytes(
        self, path: str, params: dict[str, str]
    ) -> tuple[bytes, str] | None:
        """Body and content type, or None when the app has nothing there (404)."""
        async with asyncio.timeout(REQUEST_TIMEOUT_S):
            response = await self._session.get(self._base + path, params=params)
            if response.status == 404:
                return None
            response.raise_for_status()
            return await response.read(), response.content_type

    async def async_get_status(self) -> dict[str, Any]:
        return await self.async_get(STATUS_PATH)

    async def async_post(
        self, path: str, payload: dict[str, Any], method: str = "POST"
    ) -> None:
        """Send to the app; raises HomeAssistantError with the app's own message."""
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT_S):
                response = await self._session.request(
                    method, self._base + path, json=payload
                )
                if response.ok:
                    return
                try:
                    body = await response.json(content_type=None)
                    message = body.get("message") or response.reason
                except (ValueError, ClientError):
                    message = response.reason
        except (ClientError, TimeoutError) as err:
            raise HomeAssistantError(f"Konsole nicht erreichbar: {err}") from err
        raise HomeAssistantError(message)

    async def async_get_ddp(self) -> dict[str, str] | None:
        return await ddp.async_query(self.host)


class Ps5CoolingCenterCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Polls the console's power state (DDP) and, when awake, the app."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: Ps5CoolingCenterClient,
        scan_interval: int,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name="ps5_cooling_center",
            update_interval=timedelta(seconds=scan_interval),
        )
        self.client = client
        # Set only when the user picked a fixed language; None follows Home Assistant's.
        self.entity_names: dict[str, dict[str, str]] | None = None
        self.selected_game_id: str | None = None
        # Language of the few texts the entities build themselves.
        self.language = "en"
        self._slow: dict[str, Any] = {}
        self._slow_mono: dict[str, float] = {}

    async def _async_update_data(self) -> dict[str, Any]:
        console = await self.client.async_get_ddp()
        app = None
        # In rest mode the app cannot answer; skip the request instead of waiting for its timeout.
        if console is None or console["power"] != POWER_STANDBY:
            try:
                app = await self.client.async_get_status()
            except (ClientError, TimeoutError, ValueError) as err:
                _LOGGER.debug("App-API nicht erreichbar: %s", err)

        if app is None:
            self._slow.clear()
            self._slow_mono.clear()
        else:
            await self._async_refresh_slow()

        return {"console": console, "app": app, **self._slow}

    @property
    def app_version_text(self) -> str | None:
        return (self._slow.get("system") or {}).get("app_version")

    def app_at_least(self, minimum: tuple[int, ...]) -> bool:
        try:
            version = tuple(int(part) for part in (self.app_version_text or "").split("."))
        except ValueError:
            return False
        return bool(version) and version >= minimum

    @property
    def drives_allowed(self) -> bool:
        """Only an app that keeps USB drives out of drive telemetry (2.5.2+) is asked about drives."""
        return self.app_at_least(MIN_DRIVE_APP_VERSION)

    def _drive_probe_on(self) -> bool:
        mask = (self._slow.get("config") or {}).get("probe_mask")
        return mask is not None and bool(int(mask) & PROBE_DRIVE)

    def _update_running(self) -> bool:
        job = (self._slow.get("update") or {}).get("job") or {}
        return job.get("state") in UPDATE_ACTIVE_STATES

    async def async_refresh_now(self, source: str) -> None:
        """Fetch one of the slow sources at the next update instead of waiting its turn."""
        self._slow_mono.pop(source, None)
        await self.async_refresh()

    async def _async_refresh_slow(self) -> None:
        now = time.monotonic()
        for key, (path, every_s) in SLOW_SOURCES.items():
            if key == "drives" and not (self.drives_allowed and self._drive_probe_on()):
                # Asking the drives is the app's opt-in, and only safe from app 2.5.2 on.
                self._slow.pop(key, None)
                self._slow_mono.pop(key, None)
                continue
            if key == "saves_auto" and not self.app_at_least(MIN_SAVES_AUTO_APP_VERSION):
                continue
            if key == "update" and not self.app_at_least(MIN_UPDATE_APP_VERSION):
                continue
            last = self._slow_mono.get(key)
            if key == "update" and self._update_running():
                last = None  # follow the progress
            if last is not None and now - last < every_s:
                continue
            try:
                self._slow[key] = await self.client.async_get(path)
            except (ClientError, TimeoutError, ValueError) as err:
                _LOGGER.debug("%s nicht lesbar: %s", path, err)
                continue
            self._slow_mono[key] = now
            self._slow[f"{key}_fetched"] = dt_util.utcnow()
