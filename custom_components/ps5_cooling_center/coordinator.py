"""Data update coordinator for the PS5 Cooling and System Center integration."""
from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from typing import Any

from aiohttp import ClientError
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .const import STATUS_PATH

_LOGGER = logging.getLogger(__name__)

REQUEST_TIMEOUT_S = 8


class Ps5CoolingCenterClient:
    """Thin client for the PS5 Cooling and System Center's local HTTP API."""

    def __init__(self, hass: HomeAssistant, host: str, port: int) -> None:
        self._session = async_get_clientsession(hass)
        self._url = f"http://{host}:{port}{STATUS_PATH}"

    async def async_get_status(self) -> dict[str, Any]:
        """Fetch /api/v1/status and return the parsed JSON body."""
        async with asyncio.timeout(REQUEST_TIMEOUT_S):
            response = await self._session.get(self._url)
            response.raise_for_status()
            return await response.json()


class Ps5CoolingCenterCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Polls the console's status endpoint on a fixed interval."""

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
        self._client = client

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await self._client.async_get_status()
        except (ClientError, TimeoutError) as err:
            raise UpdateFailed(f"PS5 Cooling and System Center nicht erreichbar: {err}") from err
