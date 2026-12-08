"""The PS5 Cooling and System Center integration."""
from __future__ import annotations

import json
import logging
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_SCAN_INTERVAL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import CONF_LANGUAGE, DEFAULT_SCAN_INTERVAL, DOMAIN, LANGUAGE_AUTO
from .coordinator import Ps5CoolingCenterClient, Ps5CoolingCenterCoordinator

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

CARD_FILE = "ps5-cooling-card.js"
STATIC_URL = f"/{DOMAIN}"
CARD_URL = f"{STATIC_URL}/{CARD_FILE}"

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.SELECT,
    Platform.IMAGE,
    Platform.SWITCH,
    Platform.MEDIA_PLAYER,
    Platform.NUMBER,
    Platform.UPDATE,
]


def _load_entity_names(language: str) -> dict[str, dict[str, str]]:
    """Entity names of one shipped translation, as {platform: {translation_key: name}}."""
    path = Path(__file__).parent / "translations" / f"{language}.json"
    entities = json.loads(path.read_text(encoding="utf-8")).get("entity", {})
    return {
        platform: {key: item["name"] for key, item in items.items() if "name" in item}
        for platform, items in entities.items()
    }


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the dashboard card and its picture and load the card, once per start."""
    try:
        from homeassistant.components.http import StaticPathConfig
    except ImportError:
        _LOGGER.warning("The dashboard card needs Home Assistant 2024.7 or newer")
        return True

    folder = Path(__file__).parent / "frontend"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(STATIC_URL, str(folder), True)]
    )
    # The version in the address makes browsers fetch the new file after an update.
    version = (await async_get_integration(hass, DOMAIN)).version
    add_extra_js_url(hass, f"{CARD_URL}?v={version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up PS5 Cooling and System Center from a config entry."""
    client = Ps5CoolingCenterClient(
        hass, entry.data[CONF_HOST], entry.data[CONF_PORT]
    )
    scan_interval = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    coordinator = Ps5CoolingCenterCoordinator(hass, client, scan_interval)

    language = entry.options.get(CONF_LANGUAGE, LANGUAGE_AUTO)
    coordinator.language = hass.config.language if language == LANGUAGE_AUTO else language
    if language != LANGUAGE_AUTO:
        coordinator.entity_names = await hass.async_add_executor_job(
            _load_entity_names, language
        )

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unloaded


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload the entry when its options change (scan interval, language)."""
    await hass.config_entries.async_reload(entry.entry_id)
