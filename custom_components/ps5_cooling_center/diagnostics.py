"""Diagnostics download for bug reports, without addresses, names or serial numbers."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN

TO_REDACT = {
    "host",
    "ip",
    "ssid",
    "serial_masked",
    "serial_full",
    "host-id",
    "host-name",
    "console_name",
    "user",
    "username",
    "uid",
    "uid_hex",
    "mac",
    "bind_address",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    data = {k: v for k, v in (coordinator.data or {}).items() if not k.endswith("_fetched")}
    return async_redact_data(
        {"entry": dict(entry.data), "options": dict(entry.options), "data": data},
        TO_REDACT,
    )
