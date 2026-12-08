"""Binary sensor platform for the PS5 Cooling and System Center integration."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity, get_path


@dataclass(frozen=True, kw_only=True)
class Ps5BinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describes one PS5 Cooling Center binary sensor."""

    path: tuple[str, ...]
    source: str = "app"


BINARY_SENSORS: tuple[Ps5BinarySensorEntityDescription, ...] = (
    Ps5BinarySensorEntityDescription(
        key="warning_active",
        translation_key="warning_active",
        path=("control", "warning_active"),
        device_class=BinarySensorDeviceClass.PROBLEM,
    ),
    Ps5BinarySensorEntityDescription(
        key="safety_active",
        translation_key="safety_active",
        path=("control", "safety_active"),
        device_class=BinarySensorDeviceClass.PROBLEM,
    ),
    Ps5BinarySensorEntityDescription(
        key="cpu_warning",
        translation_key="cpu_warning",
        path=("warnings", "cpu"),
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_registry_enabled_default=False,
    ),
    Ps5BinarySensorEntityDescription(
        key="soc_warning",
        translation_key="soc_warning",
        path=("warnings", "soc"),
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_registry_enabled_default=False,
    ),
    Ps5BinarySensorEntityDescription(
        key="night_mode_active",
        translation_key="night_mode_active",
        path=("control", "night_active"),
        icon="mdi:weather-night",
        entity_registry_enabled_default=False,
    ),
    Ps5BinarySensorEntityDescription(
        key="fan_available",
        translation_key="fan_available",
        path=("fan", "available"),
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_registry_enabled_default=False,
    ),
    Ps5BinarySensorEntityDescription(
        key="job_running",
        translation_key="job_running",
        source="jobs",
        path=("active",),
        device_class=BinarySensorDeviceClass.RUNNING,
        icon="mdi:progress-wrench",
    ),
    Ps5BinarySensorEntityDescription(
        key="game_running",
        translation_key="game_running",
        path=("game", "foreground"),
        device_class=BinarySensorDeviceClass.RUNNING,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up PS5 Cooling and System Center binary sensors from a config entry."""
    coordinator: Ps5CoolingCenterCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        Ps5CoolingCenterBinarySensor(coordinator, entry, description)
        for description in BINARY_SENSORS
    )


class Ps5CoolingCenterBinarySensor(Ps5CoolingCenterEntity, BinarySensorEntity):
    """A single boolean value read from /api/v1/status."""

    entity_description: Ps5BinarySensorEntityDescription

    def __init__(
        self,
        coordinator: Ps5CoolingCenterCoordinator,
        entry: ConfigEntry,
        description: Ps5BinarySensorEntityDescription,
    ) -> None:
        super().__init__(coordinator, entry)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._apply_fixed_name("binary_sensor", description.translation_key)

    @property
    def is_on(self) -> bool | None:
        description = self.entity_description
        return get_path(self.coordinator.data.get(description.source), description.path)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.key != "job_running":
            return None
        return {"what": get_path(self.coordinator.data.get("jobs"), ("what",)) or None}
