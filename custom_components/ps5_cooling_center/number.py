"""Number platform: the target temperature of the app's fan control."""
from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONFIG_PATH, DOMAIN
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity, get_path


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: Ps5CoolingCenterCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([Ps5TargetTemperature(coordinator, entry)])


class Ps5TargetTemperature(Ps5CoolingCenterEntity, NumberEntity):
    """Target temperature, within the limits the app itself reports."""

    _attr_translation_key = "target_temperature_setting"
    _attr_icon = "mdi:thermometer-check"
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    def __init__(
        self, coordinator: Ps5CoolingCenterCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_target_temperature_setting"
        self._apply_fixed_name("number", "target_temperature_setting")

    def _config(self, key: str) -> float | None:
        return get_path(self.coordinator.data.get("config"), (key,))

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def native_value(self) -> float | None:
        return self._config("target_temp_c")

    @property
    def native_min_value(self) -> float:
        return self._config("target_min_c") or 50

    @property
    def native_max_value(self) -> float:
        return self._config("target_max_c") or 85

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.client.async_post(
            CONFIG_PATH, {"target_temp_c": int(value)}, method="PUT"
        )
        await self.coordinator.async_refresh_now("config")
