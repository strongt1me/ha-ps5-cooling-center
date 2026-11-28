"""Shared base entity for the PS5 Cooling and System Center integration."""
from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import Ps5CoolingCenterCoordinator


def get_path(data: dict[str, Any] | None, path: tuple[str, ...]) -> Any:
    """Walk a nested dict, returning None if any key along the way is missing."""
    node: Any = data
    for key in path:
        if not isinstance(node, dict) or key not in node:
            return None
        node = node[key]
    return node


class Ps5CoolingCenterEntity(CoordinatorEntity[Ps5CoolingCenterCoordinator]):
    """Base entity tied to one PS5 console's config entry."""

    _attr_has_entity_name = True
    _requires_app = True

    def __init__(
        self, coordinator: Ps5CoolingCenterCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator)
        self._entry = entry
        system = (coordinator.data or {}).get("system") or {}
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="strongt1me",
            model="PS5 Cooling and System Center",
            hw_version=system.get("model"),
            sw_version=system.get("firmware_version"),
        )

    def _cover_picture(self, cover_key: str) -> str | None:
        """The proxied picture URL of one of our cover image entities, if it shows one."""
        entity_id = er.async_get(self.hass).async_get_entity_id(
            "image", DOMAIN, f"{self._entry.entry_id}_{cover_key}"
        )
        state = self.hass.states.get(entity_id) if entity_id else None
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        return state.attributes.get("entity_picture")

    def _apply_fixed_name(self, platform: str, translation_key: str) -> None:
        names = self.coordinator.entity_names
        if names and (name := names.get(platform, {}).get(translation_key)):
            self._attr_name = name

    @property
    def available(self) -> bool:
        if not super().available:
            return False
        return not self._requires_app or self.coordinator.data.get("app") is not None
