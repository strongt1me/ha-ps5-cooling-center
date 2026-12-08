"""Media player platform: the console as one card with cover, title and game list.

Turning it off sends the console to rest mode; choosing a source starts that game.
There is no turn on: waking a console from rest mode needs Remote Play.
"""
from __future__ import annotations

import logging

from aiohttp import ClientError
from homeassistant.components.media_player import (
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
    MediaType,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import COVER_PATH, DOMAIN, LAUNCH_PATH, POWER_PATH, POWER_STANDBY
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity, get_path
from .image import running_library_title_id
from .select import launchable_games

_LOGGER = logging.getLogger(__name__)

_FAN_WORD = {
    "de": "Lüfter",
    "en": "Fan",
    "fr": "Ventilateur",
    "es": "Ventilador",
    "it": "Ventola",
    "ru": "Вентилятор",
    "sv": "Fläkt",
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: Ps5CoolingCenterCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([Ps5MediaPlayer(coordinator, entry)])


class Ps5MediaPlayer(Ps5CoolingCenterEntity, MediaPlayerEntity):
    """The console; named after the device, so no name of its own."""

    _attr_name = None
    _attr_icon = "mdi:sony-playstation"
    _attr_media_content_type = MediaType.GAME
    # Stays available while the console sleeps or is off: that is a state, not a fault.
    _requires_app = False

    def __init__(
        self, coordinator: Ps5CoolingCenterCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_media_player"
        self._cached_title_id: str | None = None
        self._cached_image: tuple[bytes | None, str | None] = (None, None)

    @property
    def _app(self) -> dict | None:
        return self.coordinator.data.get("app")

    @property
    def state(self) -> MediaPlayerState:
        console = self.coordinator.data.get("console")
        if self._app is None:
            if console is None:
                return MediaPlayerState.OFF
            if console["power"] == POWER_STANDBY:
                return MediaPlayerState.STANDBY
            return MediaPlayerState.ON
        if self.media_content_id is None:
            return MediaPlayerState.IDLE
        # A game the user left for the home screen is reported as suspended.
        if get_path(self._app, ("game", "suspended")):
            return MediaPlayerState.PAUSED
        return MediaPlayerState.PLAYING

    @property
    def supported_features(self) -> MediaPlayerEntityFeature:
        if self._app is None:
            return MediaPlayerEntityFeature(0)
        features = MediaPlayerEntityFeature.TURN_OFF
        if launchable_games(self.coordinator.data):
            features |= MediaPlayerEntityFeature.SELECT_SOURCE
        return features

    @property
    def media_content_id(self) -> str | None:
        console = self.coordinator.data.get("console") or {}
        return console.get("running-app-titleid") or get_path(
            self._app, ("game", "title_id")
        )

    @property
    def media_title(self) -> str | None:
        title_id = self.media_content_id
        if title_id is None:
            return None
        for game in get_path(self.coordinator.data.get("library"), ("games",)) or []:
            if game.get("title_id") == title_id and game.get("name"):
                return game["name"]
        console = self.coordinator.data.get("console") or {}
        return (
            get_path(self._app, ("game", "title_name"))
            or console.get("running-app-name")
            or title_id
        )

    @property
    def app_name(self) -> str | None:
        """The second line of the media card: the two values one looks for first.

        For games Home Assistant's media card takes that line from the app name.
        """
        if self._app is None:
            return None
        parts = []
        if get_path(self._app, ("temperatures", "cpu_valid")):
            parts.append(f"CPU {round(self._app['temperatures']['cpu_c'])} °C")
        if get_path(self._app, ("fan", "measured_valid")):
            fan = _FAN_WORD.get(self.coordinator.language[:2], "Fan")
            parts.append(f"{fan} {round(self._app['fan']['measured_duty_pct'])} %")
        return " · ".join(parts) or None

    @property
    def source_list(self) -> list[str]:
        return list(launchable_games(self.coordinator.data))

    @property
    def source(self) -> str | None:
        running = self.media_content_id
        for label, title_id in launchable_games(self.coordinator.data).items():
            if title_id == running:
                return label
        return None

    @property
    def media_image_hash(self) -> str | None:
        return running_library_title_id(self.coordinator)

    async def async_get_media_image(self) -> tuple[bytes | None, str | None]:
        title_id = running_library_title_id(self.coordinator)
        if title_id is None:
            return None, None
        if title_id == self._cached_title_id:
            return self._cached_image
        try:
            result = await self.coordinator.client.async_get_bytes(
                COVER_PATH, {"id": title_id}
            )
        except (ClientError, TimeoutError) as err:
            _LOGGER.debug("Cover für %s nicht lesbar: %s", title_id, err)
            return None, None
        self._cached_title_id = title_id
        self._cached_image = result if result else (None, None)
        return self._cached_image

    async def async_turn_off(self) -> None:
        await self.coordinator.client.async_post(POWER_PATH, {"action": "standby"})
        await self.coordinator.async_request_refresh()

    async def async_select_source(self, source: str) -> None:
        """Start the game; the app refuses while another one runs and says why."""
        title_id = launchable_games(self.coordinator.data).get(source)
        if title_id is None:
            # Automations can name any text; Home Assistant does not check it against the list.
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="unknown_game",
                translation_placeholders={"game": source},
            )
        self.coordinator.selected_game_id = title_id
        self.coordinator.async_update_listeners()
        await self.coordinator.client.async_post(LAUNCH_PATH, {"id": title_id})
        await self.coordinator.async_request_refresh()
