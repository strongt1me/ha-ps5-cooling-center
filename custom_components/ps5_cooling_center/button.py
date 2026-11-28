"""Button platform: rest mode, power off and restart through the app's power API."""
from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.button import (
    ButtonDeviceClass,
    ButtonEntity,
    ButtonEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity


@dataclass(frozen=True, kw_only=True)
class Ps5ButtonEntityDescription(ButtonEntityDescription):
    """Describes one power action of the app's /api/v1/power."""

    action: str


BUTTONS: tuple[Ps5ButtonEntityDescription, ...] = (
    Ps5ButtonEntityDescription(
        key="standby",
        translation_key="standby",
        action="standby",
        icon="mdi:power-sleep",
    ),
    Ps5ButtonEntityDescription(
        key="power_off",
        translation_key="power_off",
        action="off",
        icon="mdi:power",
    ),
    Ps5ButtonEntityDescription(
        key="restart",
        translation_key="restart",
        action="reboot",
        device_class=ButtonDeviceClass.RESTART,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: Ps5CoolingCenterCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        Ps5CoolingCenterButton(coordinator, entry, description)
        for description in BUTTONS
    )


class Ps5CoolingCenterButton(Ps5CoolingCenterEntity, ButtonEntity):
    """Sends one power action to the console; only available while the app answers."""

    entity_description: Ps5ButtonEntityDescription

    def __init__(
        self,
        coordinator: Ps5CoolingCenterCoordinator,
        entry: ConfigEntry,
        description: Ps5ButtonEntityDescription,
    ) -> None:
        super().__init__(coordinator, entry)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._apply_fixed_name("button", description.translation_key)

    async def async_press(self) -> None:
        await self.coordinator.client.async_power(self.entity_description.action)
        await self.coordinator.async_request_refresh()
