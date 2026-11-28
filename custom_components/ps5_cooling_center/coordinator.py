"""Data update coordinator for the PS5 Cooling and System Center integration."""
from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from typing import Any

from aiohttp import ClientError
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from . import ddp
from .const import POWER_PATH, POWER_STANDBY, STATUS_PATH

_LOGGER = logging.getLogger(__name__)

REQUEST_TIMEOUT_S = 8


class Ps5CoolingCenterClient:
    """Thin client for the PS5 Cooling and System Center's local HTTP API."""

    def __init__(self, hass: HomeAssistant, host: str, port: int) -> None:
        self._session = async_get_clientsession(hass)
        self.host = host
        self._base = f"http://{host}:{port}"

    async def async_get_status(self) -> dict[str, Any]:
        """Fetch /api/v1/status and return the parsed JSON body."""
        async with asyncio.timeout(REQUEST_TIMEOUT_S):
            response = await self._session.get(self._base + STATUS_PATH)
            response.raise_for_status()
            return await response.json()

    async def async_power(self, action: str) -> None:
        """POST /api/v1/power; raises HomeAssistantError with the app's own message."""
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT_S):
                response = await self._session.post(
                    self._base + POWER_PATH, json={"action": action}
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
    """Polls the console's power state (DDP) and, when awake, the app's status."""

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

    async def _async_update_data(self) -> dict[str, Any]:
        console = await self.client.async_get_ddp()
        app = None
        # In rest mode the app cannot answer; skip the request instead of waiting for its timeout.
        if console is None or console["power"] != POWER_STANDBY:
            try:
                app = await self.client.async_get_status()
            except (ClientError, TimeoutError, ValueError) as err:
                _LOGGER.debug("App-API nicht erreichbar: %s", err)
        return {"console": console, "app": app}
