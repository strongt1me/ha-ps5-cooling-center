"""Switch platform: the app's optional measurements (probe_mask bits).

The app leaves "Risikotelemetrie" (CPU load, power, live clocks) and the frame
counter off by default; these switches change that setting in the app itself,
exactly like its own "Zusatzabfragen" card does.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from aiohttp import ClientError
from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import (
    CONFIG_PATH,
    DOMAIN,
    MIN_DRIVE_APP_VERSION,
    PROBE_DRIVE,
    PROBE_FPS,
    PROBE_RISKY,
    SAVES_AUTO_PATH,
)
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity, get_path


@dataclass(frozen=True, kw_only=True)
class Ps5ProbeSwitchDescription(SwitchEntityDescription):
    bit: int


SWITCHES: tuple[Ps5ProbeSwitchDescription, ...] = (
    Ps5ProbeSwitchDescription(
        key="probe_risky",
        translation_key="probe_risky",
        bit=PROBE_RISKY,
        icon="mdi:chip",
        entity_category=EntityCategory.CONFIG,
    ),
    Ps5ProbeSwitchDescription(
        key="probe_drive",
        translation_key="probe_drive",
        bit=PROBE_DRIVE,
        icon="mdi:harddisk",
        entity_category=EntityCategory.CONFIG,
    ),
    Ps5ProbeSwitchDescription(
        key="probe_fps",
        translation_key="probe_fps",
        bit=PROBE_FPS,
        icon="mdi:monitor-eye",
        entity_category=EntityCategory.CONFIG,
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
                Ps5ProbeSwitch(coordinator, entry, description)
                for description in SWITCHES
            ),
            Ps5SaveAutoSwitch(coordinator, entry),
            Ps5NightSwitch(coordinator, entry),
        ]
    )


class Ps5ProbeSwitch(Ps5CoolingCenterEntity, SwitchEntity):
    """One bit of the app's probe_mask."""

    entity_description: Ps5ProbeSwitchDescription

    def __init__(
        self,
        coordinator: Ps5CoolingCenterCoordinator,
        entry: ConfigEntry,
        description: Ps5ProbeSwitchDescription,
    ) -> None:
        super().__init__(coordinator, entry)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._apply_fixed_name("switch", description.translation_key)

    @property
    def available(self) -> bool:
        return super().available and self._mask() is not None

    def _mask(self) -> int | None:
        mask = get_path(self.coordinator.data.get("config"), ("probe_mask",))
        return int(mask) if mask is not None else None

    @property
    def is_on(self) -> bool | None:
        mask = self._mask()
        return None if mask is None else bool(mask & self.entity_description.bit)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._async_set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._async_set(False)

    async def _async_set(self, on: bool) -> None:
        if (
            on
            and self.entity_description.bit == PROBE_DRIVE
            and not self.coordinator.drives_allowed
        ):
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="app_too_old",
                translation_placeholders={
                    "version": self.coordinator.app_version_text or "?",
                    "minimum": ".".join(str(n) for n in MIN_DRIVE_APP_VERSION),
                },
            )
        # Read afresh: the app's own page may have changed the mask since the last poll.
        try:
            config = await self.coordinator.client.async_get(CONFIG_PATH)
        except (ClientError, TimeoutError) as err:
            raise HomeAssistantError(f"Konsole nicht erreichbar: {err}") from err
        if "probe_revert_in_s" in config:
            # A plain change would cancel the app's timed session and keep its trial bits for good.
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="probe_session_running",
                translation_placeholders={"seconds": str(config["probe_revert_in_s"])},
            )
        mask = int(config["probe_mask"])
        bit = self.entity_description.bit
        wanted = mask | bit if on else mask & ~bit
        if wanted != mask:
            await self.coordinator.client.async_post(
                CONFIG_PATH, {"probe_mask": wanted}, method="PUT"
            )
        await self.coordinator.async_refresh_now("config")


class Ps5SaveAutoSwitch(Ps5CoolingCenterEntity, SwitchEntity):
    """The app's automatic backup of saved games after a game ends (app 2.7.0+)."""

    _attr_translation_key = "save_auto"
    _attr_icon = "mdi:content-save-cog"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, coordinator: Ps5CoolingCenterCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_save_auto"
        self._apply_fixed_name("switch", "save_auto")

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.data.get("saves_auto") is not None

    @property
    def is_on(self) -> bool | None:
        return get_path(self.coordinator.data.get("saves_auto"), ("enabled",))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._async_set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._async_set(False)

    async def _async_set(self, on: bool) -> None:
        # Only the switch itself: target and number of backups stay as set in the app.
        await self.coordinator.client.async_post(SAVES_AUTO_PATH, {"enabled": on})
        await self.coordinator.async_refresh_now("saves_auto")


class Ps5NightSwitch(Ps5CoolingCenterEntity, SwitchEntity):
    """The app's night mode (its times and target temperature are set in the app)."""

    _attr_translation_key = "night_mode"
    _attr_icon = "mdi:weather-night"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, coordinator: Ps5CoolingCenterCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_night_mode"
        self._apply_fixed_name("switch", "night_mode")

    def _value(self) -> int | None:
        return get_path(self.coordinator.data.get("config"), ("night_enabled",))

    @property
    def available(self) -> bool:
        return super().available and self._value() is not None

    @property
    def is_on(self) -> bool | None:
        value = self._value()
        return None if value is None else bool(value)

    async def async_turn_on(self, **kwargs: Any) -> None:
        # The console does not know the time zone; the app's page sends it along, so do we.
        offset = dt_util.now().utcoffset()
        await self._async_set(
            {
                "night_enabled": 1,
                "night_tz_offset_min": int(offset.total_seconds() // 60) if offset else 0,
            }
        )

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._async_set({"night_enabled": 0})

    async def _async_set(self, change: dict[str, int]) -> None:
        await self.coordinator.client.async_post(CONFIG_PATH, change, method="PUT")
        await self.coordinator.async_refresh_now("config")
