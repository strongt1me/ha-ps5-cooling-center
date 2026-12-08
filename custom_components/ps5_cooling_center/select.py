"""Select platform: which game the "Start game" button launches."""
from __future__ import annotations

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import CONFIG_PATH, COOLING_PROFILES, DOMAIN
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
    async_add_entities(
        [Ps5GameSelect(coordinator, entry), Ps5ProfileSelect(coordinator, entry)]
    )


class Ps5GameSelect(Ps5CoolingCenterEntity, SelectEntity, RestoreEntity):
    """Choice of the game to start; the choice itself starts nothing."""

    _attr_translation_key = "game_to_start"
    _attr_icon = "mdi:gamepad-variant"

    def __init__(
        self, coordinator: Ps5CoolingCenterCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_game_to_start"
        self._apply_fixed_name("select", "game_to_start")

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is None or self.coordinator.selected_game_id is not None:
            return
        title_id = launchable_games(self.coordinator.data).get(last.state)
        if title_id is not None:
            self.coordinator.selected_game_id = title_id
            self.coordinator.async_update_listeners()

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

    @property
    def entity_picture(self) -> str | None:
        return self._cover_picture("cover_selected")

    async def async_select_option(self, option: str) -> None:
        self.coordinator.selected_game_id = launchable_games(self.coordinator.data)[option]
        # The cover image follows the choice; it listens to the coordinator, not to this entity.
        self.coordinator.async_update_listeners()


class Ps5ProfileSelect(Ps5CoolingCenterEntity, SelectEntity):
    """The cooling profile set in the app (a per-game rule may override it while playing)."""

    _attr_translation_key = "cooling_profile_choice"
    _attr_icon = "mdi:snowflake-thermometer"
    _attr_options = COOLING_PROFILES

    def __init__(
        self, coordinator: Ps5CoolingCenterCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_cooling_profile_choice"
        self._apply_fixed_name("select", "cooling_profile_choice")

    @property
    def available(self) -> bool:
        return super().available and self.current_option is not None

    @property
    def current_option(self) -> str | None:
        profile = get_path(self.coordinator.data.get("config"), ("profile",))
        return profile if profile in COOLING_PROFILES else None

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.client.async_post(
            CONFIG_PATH, {"profile": option}, method="PUT"
        )
        await self.coordinator.async_refresh_now("config")
