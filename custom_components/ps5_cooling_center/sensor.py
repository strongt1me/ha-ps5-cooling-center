"""Sensor platform for the PS5 Cooling and System Center integration."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfFrequency,
    UnitOfInformation,
    UnitOfPower,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import (
    DOMAIN,
    MIN_DRIVE_APP_VERSION,
    POWER_OFF,
    POWER_ON,
    POWER_STANDBY,
    PROBE_DRIVE,
)
from .coordinator import Ps5CoolingCenterCoordinator
from .entity import Ps5CoolingCenterEntity, get_path

Data = dict[str, Any]


@dataclass(frozen=True, kw_only=True)
class Ps5SensorEntityDescription(SensorEntityDescription):
    """Describes one PS5 Cooling Center sensor."""

    value_fn: Callable[[Data], Any]
    requires_app: bool = True
    drive_field: tuple[str, str] | None = None
    absent_note: str = ""
    attributes_fn: Callable[[Data], dict[str, Any] | None] | None = None


def _controller_battery(data: Data) -> int | None:
    level = get_path(data.get("system"), ("controller", "battery_pct"))
    return level if isinstance(level, (int, float)) and 0 <= level <= 100 else None


def _controller_attributes(data: Data) -> dict[str, Any] | None:
    controller = get_path(data.get("system"), ("controller",))
    if not controller:
        return None
    # The app does not always read the controller afresh: say how old the value is.
    return {
        "charging": controller.get("charging"),
        "connected": controller.get("connected"),
        "value_age_seconds": controller.get("age_s"),
    }


def _title_name(data: Data, title_id: str) -> str:
    name = get_path(data.get("playtime"), ("titles", title_id))
    if name:
        return name
    for game in get_path(data.get("library"), ("games",)) or []:
        if game.get("title_id") == title_id and game.get("name"):
            return game["name"]
    return title_id


def _playtime_today(data: Data) -> int | None:
    """Seconds played in sessions that began today, the running one included."""
    playtime = data.get("playtime")
    if not playtime or not playtime.get("enabled", True):
        return None
    midnight = dt_util.start_of_local_day().timestamp()
    sessions = list(playtime.get("sessions") or [])
    if playtime.get("live"):
        sessions.append(playtime["live"])
    return sum(int(s.get("play", 0)) for s in sessions if s.get("start", 0) >= midnight)


def _last_session(data: Data) -> dict[str, Any] | None:
    sessions = get_path(data.get("playtime"), ("sessions",)) or []
    return max(sessions, key=lambda s: s.get("end", 0)) if sessions else None


def _last_session_title(data: Data) -> str | None:
    session = _last_session(data)
    return _title_name(data, session["id"]) if session else None


def _last_session_attributes(data: Data) -> dict[str, Any] | None:
    session = _last_session(data)
    if not session:
        return None
    return {
        "title_id": session.get("id"),
        "play_minutes": round(session.get("play", 0) / 60, 1),
        "ended": dt_util.utc_from_timestamp(session.get("end", 0)).isoformat(),
        "cpu_max": session.get("cpu_max"),
        "soc_max": session.get("soc_max"),
        "fan_max": session.get("fan_max"),
    }


def _last_session_temperature(data: Data) -> int | None:
    session = _last_session(data)
    if not session:
        return None
    values = [v for v in (session.get("cpu_max"), session.get("soc_max")) if v]
    return max(values) if values else None


def _last_save_backup(data: Data) -> datetime | None:
    when = get_path(data.get("saves_auto"), ("last", "when"))
    return dt_util.utc_from_timestamp(when) if when else None


def _last_save_attributes(data: Data) -> dict[str, Any] | None:
    last = get_path(data.get("saves_auto"), ("last",))
    if not last:
        return None
    return {
        "game": _title_name(data, last.get("id", "")),
        "result": last.get("result"),
        "message": last.get("text"),
    }


def _app(
    path: tuple[str, ...],
    valid: tuple[str, ...] | None = None,
    transform: Callable[[Any], Any] | None = None,
) -> Callable[[Data], Any]:
    def value(data: Data) -> Any:
        app = data.get("app")
        if valid is not None and not get_path(app, valid):
            return None
        result = get_path(app, path)
        if transform is not None and result is not None:
            result = transform(result)
        return result

    return value


def _tenths(value: Any) -> float:
    return round(value / 10, 1)


def _system(path: tuple[str, ...]) -> Callable[[Data], Any]:
    return lambda data: get_path(data.get("system"), path)


def _free_space(mount: str) -> Callable[[Data], Any]:
    def value(data: Data) -> Any:
        for volume in get_path(data.get("system"), ("volumes",)) or []:
            if volume.get("path") == mount:
                return volume.get("free_bytes")
        return None

    return value


def _drive(data: Data, field: str, wanted: str) -> dict[str, Any] | None:
    for drive in get_path(data.get("drives"), ("drives",)) or []:
        if drive.get(field) == wanted:
            return drive
    return None


def _drive_temperature(field: str, wanted: str) -> Callable[[Data], Any]:
    def value(data: Data) -> Any:
        drive = _drive(data, field, wanted)
        if drive is None or not drive.get("temp_valid"):
            return None
        return drive.get("temp_c")

    return value


def _last_boot(data: Data) -> datetime | None:
    uptime = get_path(data.get("system"), ("uptime_sec",))
    fetched = data.get("system_fetched")
    if uptime is None or fetched is None:
        return None
    return (fetched - timedelta(seconds=uptime)).replace(second=0, microsecond=0)


def _wifi_signal(data: Data) -> Any:
    network = get_path(data.get("system"), ("network",)) or {}
    return network.get("signal_pct") if network.get("kind") == "wlan" else None


def _running_payloads(data: Data) -> int | None:
    return get_path(data.get("payloads"), ("count",))


def _power_state(data: Data) -> str:
    console = data.get("console")
    if console is not None:
        return console["power"]
    return POWER_ON if data.get("app") is not None else POWER_OFF


def _running_title(data: Data) -> str | None:
    console = data.get("console") or {}
    return console.get("running-app-name") or get_path(
        data.get("app"), ("game", "title_name")
    )


SENSORS: tuple[Ps5SensorEntityDescription, ...] = (
    Ps5SensorEntityDescription(
        key="power_state",
        translation_key="power_state",
        value_fn=_power_state,
        requires_app=False,
        device_class=SensorDeviceClass.ENUM,
        options=[POWER_ON, POWER_STANDBY, POWER_OFF],
        icon="mdi:sony-playstation",
    ),
    Ps5SensorEntityDescription(
        key="cpu_temperature",
        translation_key="cpu_temperature",
        value_fn=_app(("temperatures", "cpu_c"), ("temperatures", "cpu_valid")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    Ps5SensorEntityDescription(
        key="soc_temperature",
        translation_key="soc_temperature",
        value_fn=_app(("temperatures", "soc_c"), ("temperatures", "soc_valid")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    Ps5SensorEntityDescription(
        key="gpu_temperature",
        translation_key="gpu_temperature",
        value_fn=_app(("temperatures", "gpu_c"), ("temperatures", "gpu_valid")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="hottest_temperature",
        translation_key="hottest_temperature",
        value_fn=_app(("temperatures", "hottest_c")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    Ps5SensorEntityDescription(
        key="cpu_load",
        translation_key="cpu_load",
        value_fn=_app(("load", "cpu_pct"), ("load", "cpu_valid")),
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:cpu-64-bit",
    ),
    Ps5SensorEntityDescription(
        key="soc_power",
        translation_key="soc_power",
        value_fn=_app(("load", "soc_power_w")),
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="cpu_frequency",
        translation_key="cpu_frequency",
        value_fn=_app(("load", "cpu_mhz")),
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.MEGAHERTZ,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="fan_duty",
        translation_key="fan_duty",
        value_fn=_app(("fan", "measured_duty_pct"), ("fan", "measured_valid")),
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:fan",
    ),
    Ps5SensorEntityDescription(
        key="fan_target_duty",
        translation_key="fan_target_duty",
        value_fn=_app(("fan", "target_duty_pct")),
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:fan-chevron-up",
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="fan_threshold",
        translation_key="fan_threshold",
        value_fn=_app(("fan", "threshold_c")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="target_temperature",
        translation_key="target_temperature",
        value_fn=_app(("control", "effective_target_c")),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="average_temperature",
        translation_key="average_temperature",
        value_fn=_app(("control", "avg_temp_c10"), transform=_tenths),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="cooling_profile",
        translation_key="cooling_profile",
        value_fn=_app(("control", "profile")),
        icon="mdi:snowflake-thermometer",
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="game_title",
        translation_key="game_title",
        value_fn=_running_title,
        requires_app=False,
        icon="mdi:controller-classic",
    ),
    Ps5SensorEntityDescription(
        key="game_state",
        translation_key="game_state",
        value_fn=_app(("game", "state")),
        icon="mdi:controller-classic",
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="frame_rate",
        translation_key="frame_rate",
        value_fn=_app(("fps", "fps"), ("fps", "valid")),
        native_unit_of_measurement="fps",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:monitor-eye",
    ),
    Ps5SensorEntityDescription(
        key="gpu_clock",
        translation_key="gpu_clock",
        value_fn=_app(("load", "clocks", "gfx_mhz")),
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.MEGAHERTZ,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    Ps5SensorEntityDescription(
        key="power_live",
        translation_key="power_live",
        value_fn=_app(("power", "live_w"), ("power", "valid")),
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
    ),
    Ps5SensorEntityDescription(
        key="gpu_power",
        translation_key="gpu_power",
        value_fn=_app(("power", "gpu_w"), ("power", "valid")),
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        entity_registry_enabled_default=False,
    ),
    Ps5SensorEntityDescription(
        key="last_boot",
        translation_key="last_boot",
        value_fn=_last_boot,
        device_class=SensorDeviceClass.TIMESTAMP,
    ),
    Ps5SensorEntityDescription(
        key="free_space_internal",
        translation_key="free_space_internal",
        value_fn=_free_space("/user"),
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIGABYTES,
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:harddisk",
    ),
    Ps5SensorEntityDescription(
        key="free_space_extended",
        translation_key="free_space_extended",
        value_fn=_free_space("/mnt/ext1"),
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIGABYTES,
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:harddisk-plus",
    ),
    Ps5SensorEntityDescription(
        key="free_space_usb",
        translation_key="free_space_usb",
        value_fn=_free_space("/mnt/usb0"),
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIGABYTES,
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:usb-flash-drive",
    ),
    Ps5SensorEntityDescription(
        key="m2_temperature",
        translation_key="m2_temperature",
        value_fn=_drive_temperature("kind", "m2_expansion"),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        drive_field=("kind", "m2_expansion"),
        absent_note="Kein M.2-Laufwerk erkannt.",
    ),
    Ps5SensorEntityDescription(
        key="usb_temperature",
        translation_key="usb_temperature",
        value_fn=_drive_temperature("mount", "/mnt/usb0"),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        drive_field=("mount", "/mnt/usb0"),
        absent_note="An usb0 ist kein Laufwerk eingehängt.",
    ),
    Ps5SensorEntityDescription(
        key="controller_battery",
        translation_key="controller_battery",
        value_fn=_controller_battery,
        attributes_fn=_controller_attributes,
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    Ps5SensorEntityDescription(
        key="playtime_today",
        translation_key="playtime_today",
        value_fn=_playtime_today,
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.MINUTES,
        suggested_display_precision=0,
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:timer-outline",
    ),
    Ps5SensorEntityDescription(
        key="last_session",
        translation_key="last_session",
        value_fn=_last_session_title,
        attributes_fn=_last_session_attributes,
        icon="mdi:history",
    ),
    Ps5SensorEntityDescription(
        key="last_session_temperature",
        translation_key="last_session_temperature",
        value_fn=_last_session_temperature,
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
    ),
    Ps5SensorEntityDescription(
        key="last_save_backup",
        translation_key="last_save_backup",
        value_fn=_last_save_backup,
        attributes_fn=_last_save_attributes,
        device_class=SensorDeviceClass.TIMESTAMP,
        icon="mdi:content-save-check",
    ),
    Ps5SensorEntityDescription(
        key="running_payloads",
        translation_key="running_payloads",
        value_fn=_running_payloads,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:application-cog",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    Ps5SensorEntityDescription(
        key="ip_address",
        translation_key="ip_address",
        value_fn=_system(("network", "ip")),
        icon="mdi:ip-network",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    Ps5SensorEntityDescription(
        key="wifi_signal",
        translation_key="wifi_signal",
        value_fn=_wifi_signal,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:wifi",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    Ps5SensorEntityDescription(
        key="firmware",
        translation_key="firmware",
        value_fn=_system(("firmware_version",)),
        icon="mdi:chip",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    Ps5SensorEntityDescription(
        key="app_version",
        translation_key="app_version",
        value_fn=_system(("app_version",)),
        icon="mdi:information-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up PS5 Cooling and System Center sensors from a config entry."""
    coordinator: Ps5CoolingCenterCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        Ps5CoolingCenterSensor(coordinator, entry, description)
        for description in SENSORS
    )


class Ps5CoolingCenterSensor(Ps5CoolingCenterEntity, SensorEntity):
    """A single value read from the console or the app."""

    entity_description: Ps5SensorEntityDescription

    def __init__(
        self,
        coordinator: Ps5CoolingCenterCoordinator,
        entry: ConfigEntry,
        description: Ps5SensorEntityDescription,
    ) -> None:
        super().__init__(coordinator, entry)
        self.entity_description = description
        self._requires_app = description.requires_app
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._apply_fixed_name("sensor", description.translation_key)

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator.data)

    def _drive_attributes(self) -> dict[str, Any] | None:
        """Why a drive shows no temperature: the app's own wording, or ours when it said nothing."""
        data = self.coordinator.data
        drive = _drive(data, *self.entity_description.drive_field)
        if drive is not None:
            return {"source": drive.get("temp_sensor"), "note": drive.get("temp_note")}
        if not self.coordinator.drives_allowed:
            minimum = ".".join(str(n) for n in MIN_DRIVE_APP_VERSION)
            return {
                "source": "app_too_old",
                "note": f"Laufwerke werden erst ab App {minimum} abgefragt.",
            }
        mask = get_path(data.get("config"), ("probe_mask",))
        if mask is not None and not int(mask) & PROBE_DRIVE:
            return {
                "source": "telemetry_off",
                "note": "Laufwerkstelemetrie ist in der App ausgeschaltet.",
            }
        if data.get("drives") is None:
            return None
        return {"source": "not_present", "note": self.entity_description.absent_note}

    @property
    def entity_picture(self) -> str | None:
        if self.entity_description.key == "game_title":
            return self._cover_picture("cover_running")
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        key = self.entity_description.key
        if self.entity_description.drive_field is not None:
            return self._drive_attributes()
        if self.entity_description.attributes_fn is not None:
            return self.entity_description.attributes_fn(self.coordinator.data)
        if key == "running_payloads":
            payloads = get_path(self.coordinator.data.get("payloads"), ("payloads",)) or []
            return {"payloads": sorted(p.get("name", "?") for p in payloads)}
        if key != "power_state":
            return None
        console = self.coordinator.data.get("console") or {}
        return {
            "host_name": console.get("host-name"),
            "host_id": console.get("host-id"),
            "system_version": console.get("system-version"),
            "running_app_title_id": console.get("running-app-titleid"),
        }
