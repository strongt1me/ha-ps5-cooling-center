"""Sensor platform for the PS5 Cooling and System Center integration."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    PERCENTAGE,
    UnitOfFrequency,
    UnitOfPower,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity, get_path


@dataclass(frozen=True, kw_only=True)
class Ps5SensorEntityDescription(SensorEntityDescription):
    """Describes one PS5 Cooling Center sensor, read from /api/v1/status."""

    path: tuple[str, ...]
    valid_path: tuple[str, ...] | None = None
    transform: Callable[[Any], Any] | None = None


def _tenths(value: Any) -> float | None:
    return None if value is None else round(value / 10, 1)


SENSORS: tuple[Ps5SensorEntityDescription, ...] = (
    Ps5SensorEntityDescription(
        key="cpu_temperature",
        translation_key="cpu_temperature",
        path=("temperatures", "cpu_c"),
        valid_path=("temperatures", "cpu_valid"),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    Ps5SensorEntityDescription(
        key="soc_temperature",
        translation_key="soc_temperature",
        path=("temperatures", "soc_c"),
        valid_path=("temperatures", "soc_valid"),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    Ps5SensorEntityDescription(
        key="gpu_temperature",
        translation_key="gpu_temperature",
        path=("temperatures", "gpu_c"),
        valid_path=("temperatures", "gpu_valid"),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="hottest_temperature",
        translation_key="hottest_temperature",
        path=("temperatures", "hottest_c"),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    Ps5SensorEntityDescription(
        key="cpu_load",
        translation_key="cpu_load",
        path=("load", "cpu_pct"),
        valid_path=("load", "cpu_valid"),
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:cpu-64-bit",
    ),
    Ps5SensorEntityDescription(
        key="soc_power",
        translation_key="soc_power",
        path=("load", "soc_power_w"),
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="cpu_frequency",
        translation_key="cpu_frequency",
        path=("load", "cpu_mhz"),
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.MEGAHERTZ,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="fan_duty",
        translation_key="fan_duty",
        path=("fan", "measured_duty_pct"),
        valid_path=("fan", "measured_valid"),
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:fan",
    ),
    Ps5SensorEntityDescription(
        key="fan_target_duty",
        translation_key="fan_target_duty",
        path=("fan", "target_duty_pct"),
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:fan-chevron-up",
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="fan_threshold",
        translation_key="fan_threshold",
        path=("fan", "threshold_c"),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="target_temperature",
        translation_key="target_temperature",
        path=("control", "effective_target_c"),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="average_temperature",
        translation_key="average_temperature",
        path=("control", "avg_temp_c10"),
        transform=_tenths,
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="cooling_profile",
        translation_key="cooling_profile",
        path=("control", "profile"),
        icon="mdi:snowflake-thermometer",
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="game_title",
        translation_key="game_title",
        path=("game", "title_name"),
        icon="mdi:controller-classic",
    ),
    Ps5SensorEntityDescription(
        key="game_state",
        translation_key="game_state",
        path=("game", "state"),
        icon="mdi:controller-classic",
        entity_registry_enabled_default=False,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up PS5 Cooling and System Center sensors from a config entry."""
    coordinator: Ps5CoolingCenterCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        Ps5CoolingCenterSensor(coordinator, entry, description)
        for description in SENSORS
    )


class Ps5CoolingCenterSensor(Ps5CoolingCenterEntity, SensorEntity):
    """A single value read from /api/v1/status."""

    entity_description: Ps5SensorEntityDescription

    def __init__(
        self,
        coordinator: Ps5CoolingCenterCoordinator,
        entry: ConfigEntry,
        description: Ps5SensorEntityDescription,
    ) -> None:
        super().__init__(coordinator, entry)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"

    @property
    def native_value(self) -> Any:
        description = self.entity_description
        if description.valid_path is not None:
            if not get_path(self.coordinator.data, description.valid_path):
                return None
        value = get_path(self.coordinator.data, description.path)
        if description.transform is not None:
            value = description.transform(value)
        return value
