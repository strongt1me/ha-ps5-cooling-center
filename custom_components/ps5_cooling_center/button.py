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
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CLOSE_PATH, DOMAIN, LAUNCH_PATH, POWER_PATH
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity, get_path
from .select import launchable_games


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
        [
            *(
                Ps5CoolingCenterButton(coordinator, entry, description)
                for description in BUTTONS
            ),
            Ps5StartGameButton(coordinator, entry),
            Ps5CloseGameButton(coordinator, entry),
        ]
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
        await self.coordinator.client.async_post(
            POWER_PATH, {"action": self.entity_description.action}
        )
        await self.coordinator.async_request_refresh()


class Ps5StartGameButton(Ps5CoolingCenterEntity, ButtonEntity):
    """Starts the game chosen in the select; the app refuses while another game runs."""

    _attr_translation_key = "start_game"
    _attr_icon = "mdi:play-circle"

    def __init__(
        self, coordinator: Ps5CoolingCenterCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_start_game"
        self._apply_fixed_name("button", "start_game")

    @property
    def available(self) -> bool:
        return super().available and bool(launchable_games(self.coordinator.data))

    async def async_press(self) -> None:
        title_id = self.coordinator.selected_game_id
        if title_id not in launchable_games(self.coordinator.data).values():
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="no_game_selected"
            )
        await self.coordinator.client.async_post(LAUNCH_PATH, {"id": title_id})
        await self.coordinator.async_request_refresh()


class Ps5CloseGameButton(Ps5CoolingCenterEntity, ButtonEntity):
    """Ends the running game. Unsaved progress is lost, so it is off until the user enables it."""

    _attr_translation_key = "close_game"
    _attr_icon = "mdi:close-octagon"
    _attr_entity_registry_enabled_default = False

    def __init__(
        self, coordinator: Ps5CoolingCenterCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_close_game"
        self._apply_fixed_name("button", "close_game")

    def _running(self) -> str | None:
        return get_path(self.coordinator.data.get("app"), ("game", "title_id"))

    @property
    def available(self) -> bool:
        return super().available and bool(self._running())

    async def async_press(self) -> None:
        # The app closes only the title named here, never another one.
        await self.coordinator.client.async_post(CLOSE_PATH, {"id": self._running()})
        await self.coordinator.async_request_refresh()
