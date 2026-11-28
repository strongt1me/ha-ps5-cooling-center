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

from .const import DOMAIN, POWER_OFF, POWER_ON, POWER_STANDBY
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity, get_path

Data = dict[str, Any]


@dataclass(frozen=True, kw_only=True)
class Ps5SensorEntityDescription(SensorEntityDescription):
    """Describes one PS5 Cooling Center sensor."""

    value_fn: Callable[[Data], Any]
    requires_app: bool = True


def _app(
    path: tuple[str, ...],
    valid: tuple[str, ...] | None = None,
    transform: Callable[[Any], Any] | None = None,
) -> Callable[[Data], Any]:
    def value(data: Data) -> Any:
        app = data.get("app")
        if valid is not None and not get_path(app, valid):
            return None
        result = get_path(app, path)
        if transform is not None and result is not None:
            result = transform(result)
        return result

    return value


def _tenths(value: Any) -> float:
    return round(value / 10, 1)


def _power_state(data: Data) -> str:
    console = data.get("console")
    if console is not None:
        return console["power"]
    return POWER_ON if data.get("app") is not None else POWER_OFF


def _running_title(data: Data) -> str | None:
    console = data.get("console") or {}
    return console.get("running-app-name") or get_path(
        data.get("app"), ("game", "title_name")
    )


SENSORS: tuple[Ps5SensorEntityDescription, ...] = (
    Ps5SensorEntityDescription(
        key="power_state",
        translation_key="power_state",
        value_fn=_power_state,
        requires_app=False,
        device_class=SensorDeviceClass.ENUM,
        options=[POWER_ON, POWER_STANDBY, POWER_OFF],
        icon="mdi:sony-playstation",
    ),
    Ps5SensorEntityDescription(
        key="cpu_temperature",
        translation_key="cpu_temperature",
        value_fn=_app(("temperatures", "cpu_c"), ("temperatures", "cpu_valid")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    Ps5SensorEntityDescription(
        key="soc_temperature",
        translation_key="soc_temperature",
        value_fn=_app(("temperatures", "soc_c"), ("temperatures", "soc_valid")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    Ps5SensorEntityDescription(
        key="gpu_temperature",
        translation_key="gpu_temperature",
        value_fn=_app(("temperatures", "gpu_c"), ("temperatures", "gpu_valid")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="hottest_temperature",
        translation_key="hottest_temperature",
        value_fn=_app(("temperatures", "hottest_c")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    Ps5SensorEntityDescription(
        key="cpu_load",
        translation_key="cpu_load",
        value_fn=_app(("load", "cpu_pct"), ("load", "cpu_valid")),
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:cpu-64-bit",
    ),
    Ps5SensorEntityDescription(
        key="soc_power",
        translation_key="soc_power",
        value_fn=_app(("load", "soc_power_w")),
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="cpu_frequency",
        translation_key="cpu_frequency",
        value_fn=_app(("load", "cpu_mhz")),
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.MEGAHERTZ,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="fan_duty",
        translation_key="fan_duty",
        value_fn=_app(("fan", "measured_duty_pct"), ("fan", "measured_valid")),
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:fan",
    ),
    Ps5SensorEntityDescription(
        key="fan_target_duty",
        translation_key="fan_target_duty",
        value_fn=_app(("fan", "target_duty_pct")),
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:fan-chevron-up",
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="fan_threshold",
        translation_key="fan_threshold",
        value_fn=_app(("fan", "threshold_c")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="target_temperature",
        translation_key="target_temperature",
        value_fn=_app(("control", "effective_target_c")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="average_temperature",
        translation_key="average_temperature",
        value_fn=_app(("control", "avg_temp_c10"), transform=_tenths),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="cooling_profile",
        translation_key="cooling_profile",
        value_fn=_app(("control", "profile")),
        icon="mdi:snowflake-thermometer",
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="game_title",
        translation_key="game_title",
        value_fn=_running_title,
        requires_app=False,
        icon="mdi:controller-classic",
    ),
    Ps5SensorEntityDescription(
        key="game_state",
        translation_key="game_state",
        value_fn=_app(("game", "state")),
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
    """A single value read from the console or the app."""

    entity_description: Ps5SensorEntityDescription

    def __init__(
        self,
        coordinator: Ps5CoolingCenterCoordinator,
        entry: ConfigEntry,
        description: Ps5SensorEntityDescription,
    ) -> None:
        super().__init__(coordinator, entry)
        self.entity_description = description
        self._requires_app = description.requires_app
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._apply_fixed_name("sensor", description.translation_key)

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.key != "power_state":
            return None
        console = self.coordinator.data.get("console") or {}
        return {
            "host_name": console.get("host-name"),
            "host_id": console.get("host-id"),
            "system_version": console.get("system-version"),
            "running_app_title_id": console.get("running-app-titleid"),
        }
