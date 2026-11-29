"""The PS5 Cooling and System Center integration."""
from __future__ import annotations

import json
from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_SCAN_INTERVAL, Platform
from homeassistant.core import HomeAssistant

from .const import CONF_LANGUAGE, DEFAULT_SCAN_INTERVAL, DOMAIN, LANGUAGE_AUTO
from .coordinator import Ps5CoolingCenterClient, Ps5CoolingCenterCoordinator

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.SELECT,
    Platform.IMAGE,
    Platform.SWITCH,
]


def _load_entity_names(language: str) -> dict[str, dict[str, str]]:
    """Entity names of one shipped translation, as {platform: {translation_key: name}}."""
    path = Path(__file__).parent / "translations" / f"{language}.json"
    entities = json.loads(path.read_text(encoding="utf-8")).get("entity", {})
    return {
        platform: {key: item["name"] for key, item in items.items() if "name" in item}
        for platform, items in entities.items()
    }


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up PS5 Cooling and System Center from a config entry."""
    client = Ps5CoolingCenterClient(
        hass, entry.data[CONF_HOST], entry.data[CONF_PORT]
    )
    scan_interval = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    coordinator = Ps5CoolingCenterCoordinator(hass, client, scan_interval)

    language = entry.options.get(CONF_LANGUAGE, LANGUAGE_AUTO)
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
