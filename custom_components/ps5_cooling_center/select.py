"""Select platform: which game the "Start game" button launches."""
from __future__ import annotations

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity, get_path


def launchable_games(data: dict[str, Any]) -> dict[str, str]:
    """Option label -> title ID of every game the app can start, sorted by name."""
    games = [
        g
        for g in get_path(data.get("library"), ("games",)) or []
        if g.get("can_launch") and g.get("title_id")
    ]
    names = [g.get("name") or g["title_id"] for g in games]
    options: dict[str, str] = {}
    for game, name in sorted(zip(games, names), key=lambda pair: pair[1].casefold()):
        label = name if names.count(name) == 1 else f"{name} ({game['title_id']})"
        options[label] = game["title_id"]
    return options


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: Ps5CoolingCenterCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([Ps5GameSelect(coordinator, entry)])


class Ps5GameSelect(Ps5CoolingCenterEntity, SelectEntity):
    """Choice of the game to start; the choice itself starts nothing."""

    _attr_translation_key = "game_to_start"
    _attr_icon = "mdi:gamepad-variant"

    def __init__(
        self, coordinator: Ps5CoolingCenterCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_game_to_start"
        self._apply_fixed_name("select", "game_to_start")

    @property
    def available(self) -> bool:
        return super().available and bool(self.options)

    @property
    def options(self) -> list[str]:
        return list(launchable_games(self.coordinator.data))

    @property
    def current_option(self) -> str | None:
        selected = self.coordinator.selected_game_id
        for label, title_id in launchable_games(self.coordinator.data).items():
            if title_id == selected:
                return label
        return None

    async def async_select_option(self, option: str) -> None:
        self.coordinator.selected_game_id = launchable_games(self.coordinator.data)[option]
        self.async_write_ha_state()
