"""Update platform: the app's self-update from its GitHub releases (app 2.8.0 or newer).

The app searches for new versions itself (once a day, unless switched off there); this
entity only shows what the app knows and asks it to install.
"""
from __future__ import annotations

from typing import Any

from homeassistant.components.update import UpdateEntity, UpdateEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, UPDATE_ACTIVE_STATES, UPDATE_PATH
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity, get_path

_SUMMARY = {
    "de": "Installieren lädt die App und die Kacheln, die schon auf der Konsole sind. Die App startet danach neu.",
    "en": "Installing loads the app and the tiles already on the console. The app restarts afterwards.",
    "es": "La instalación carga la app y los iconos que ya están en la consola. Después la app se reinicia.",
    "fr": "L’installation charge l’app et les tuiles déjà présentes sur la console. L’app redémarre ensuite.",
    "it": "L’installazione carica l’app e i riquadri già presenti sulla console. Poi l’app si riavvia.",
    "ru": "Установка загрузит приложение и значки, уже имеющиеся на консоли. Затем приложение перезапустится.",
    "sv": "Installationen hämtar appen och de rutor som redan finns på konsolen. Sedan startar appen om.",
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: Ps5CoolingCenterCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([Ps5AppUpdate(coordinator, entry)])


class Ps5AppUpdate(Ps5CoolingCenterEntity, UpdateEntity):
    """The version of the app on the console and the newest release it found."""

    _attr_translation_key = "app_update"
    _attr_title = "PS5 Cooling and System Center - Pro"
    _attr_supported_features = (
        UpdateEntityFeature.INSTALL | UpdateEntityFeature.PROGRESS
    )

    def __init__(
        self, coordinator: Ps5CoolingCenterCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_app_update"
        self._apply_fixed_name("update", "app_update")

    def _info(self, *path: str) -> Any:
        return get_path(self.coordinator.data.get("update"), path)

    @property
    def available(self) -> bool:
        return super().available and self.installed_version is not None

    @property
    def installed_version(self) -> str | None:
        return self._info("current") or None

    @property
    def latest_version(self) -> str | None:
        latest = self._info("latest")
        if not latest:
            return None  # the app has not found a release yet
        # The app's own comparison decides, so a test build is not offered an older release.
        return latest if self._info("newer") else self.installed_version

    @property
    def release_url(self) -> str | None:
        url = self._info("url")
        return url if url and url.startswith("https://github.com/") else None

    @property
    def release_summary(self) -> str | None:
        if not self._info("newer"):
            return None
        return _SUMMARY.get(self.coordinator.language[:2], _SUMMARY["en"])

    @property
    def in_progress(self) -> bool:
        return self._info("job", "state") in UPDATE_ACTIVE_STATES

    @property
    def update_percentage(self) -> int | None:
        total = self._info("job", "total")
        if self._info("job", "state") != "downloading" or not total:
            return None
        return min(100, int(self._info("job", "done") * 100 / total))

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        state = self._info("job", "state")
        if not state or state == "idle":
            return None
        # The app's own words, for example why an installation failed.
        return {"status": state, "message": self._info("job", "message")}

    async def async_install(
        self, version: str | None, backup: bool, **kwargs: Any
    ) -> None:
        # The app refuses while one of its jobs runs; its message reaches the user.
        await self.coordinator.client.async_post(UPDATE_PATH, {"action": "install"})
        await self.coordinator.async_refresh_now("update")
