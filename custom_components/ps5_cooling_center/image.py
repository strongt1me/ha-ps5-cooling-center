"""Image platform: game covers, fetched by Home Assistant from the app.

The app refuses cross-site requests to its API, so a browser cannot load
/api/v1/library/cover directly; Home Assistant fetches it and serves it
through its own image proxy instead.
"""
from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass

from aiohttp import ClientError
from homeassistant.components.image import ImageEntity, ImageEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import COVER_PATH, DOMAIN
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity, get_path

_LOGGER = logging.getLogger(__name__)


def running_library_title_id(coordinator: Ps5CoolingCenterCoordinator) -> str | None:
    """The running title, but only one of the library: the app has covers for those alone."""
    console = coordinator.data.get("console") or {}
    title_id = console.get("running-app-titleid") or get_path(
        coordinator.data.get("app"), ("game", "title_id")
    )
    library = get_path(coordinator.data.get("library"), ("games",)) or []
    return title_id if any(g.get("title_id") == title_id for g in library) else None


def _selected_title_id(coordinator: Ps5CoolingCenterCoordinator) -> str | None:
    return coordinator.selected_game_id


@dataclass(frozen=True, kw_only=True)
class Ps5CoverDescription(ImageEntityDescription):
    title_id_fn: Callable[[Ps5CoolingCenterCoordinator], str | None]


COVERS: tuple[Ps5CoverDescription, ...] = (
    Ps5CoverDescription(
        key="cover_selected",
        translation_key="cover_selected",
        title_id_fn=_selected_title_id,
    ),
    Ps5CoverDescription(
        key="cover_running",
        translation_key="cover_running",
        title_id_fn=running_library_title_id,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: Ps5CoolingCenterCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        Ps5CoverImage(hass, coordinator, entry, description) for description in COVERS
    )


class Ps5CoverImage(Ps5CoolingCenterEntity, ImageEntity):
    """The cover of one game; unavailable while there is no such game."""

    entity_description: Ps5CoverDescription

    def __init__(
        self,
        hass: HomeAssistant,
        coordinator: Ps5CoolingCenterCoordinator,
        entry: ConfigEntry,
        description: Ps5CoverDescription,
    ) -> None:
        super().__init__(coordinator, entry)
        ImageEntity.__init__(self, hass)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._apply_fixed_name("image", description.translation_key)
        self._title_id = description.title_id_fn(coordinator)
        self._attr_image_last_updated = dt_util.utcnow() if self._title_id else None
        self._cached_title_id: str | None = None
        self._cached_image: bytes | None = None

    @property
    def available(self) -> bool:
        return super().available and self._title_id is not None

    @callback
    def _handle_coordinator_update(self) -> None:
        title_id = self.entity_description.title_id_fn(self.coordinator)
        if title_id != self._title_id:
            self._title_id = title_id
            self._attr_image_last_updated = dt_util.utcnow() if title_id else None
        super()._handle_coordinator_update()

    async def async_image(self) -> bytes | None:
        title_id = self._title_id
        if title_id is None:
            return None
        if title_id == self._cached_title_id:
            return self._cached_image
        try:
            result = await self.coordinator.client.async_get_bytes(
                COVER_PATH, {"id": title_id}
            )
        except (ClientError, TimeoutError) as err:
            _LOGGER.debug("Cover für %s nicht lesbar: %s", title_id, err)
            return None
        image, content_type = result if result else (None, None)
        if content_type:
            self._attr_content_type = content_type
        self._cached_title_id, self._cached_image = title_id, image
        return image
