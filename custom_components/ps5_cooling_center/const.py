"""Constants for the PS5 Cooling and System Center integration."""

DOMAIN = "ps5_cooling_center"

DEFAULT_PORT = 8086
DEFAULT_SCAN_INTERVAL = 10

STATUS_PATH = "/api/v1/status"
POWER_PATH = "/api/v1/power"
SYSTEM_PATH = "/api/v1/system"
PAYLOADS_PATH = "/api/v1/payloads"
LIBRARY_PATH = "/api/v1/library"
LAUNCH_PATH = "/api/v1/library/launch"
COVER_PATH = "/api/v1/library/cover"
CONFIG_PATH = "/api/v1/config"

DRIVES_PATH = "/api/v1/drives"

# Bits of the app's probe_mask (ps5tm.h): measurements the app leaves off by default.
PROBE_RISKY = 0x08
PROBE_DRIVE = 0x10
PROBE_FPS = 0x20

# Polled less often than the status: (path, seconds between fetches).
# "config" comes before "drives": the drives are only asked while the app has drive telemetry on.
SLOW_SOURCES = {
    "system": (SYSTEM_PATH, 60),
    "payloads": (PAYLOADS_PATH, 30),
    "library": (LIBRARY_PATH, 300),
    "config": (CONFIG_PATH, 30),
    "drives": (DRIVES_PATH, 60),
}

DDP_PORT = 9302
DDP_PROTOCOL_VERSION = "00030010"

CONF_LANGUAGE = "language"
LANGUAGE_AUTO = "auto"
LANGUAGES = [LANGUAGE_AUTO, "de", "en"]

POWER_ON = "on"
POWER_STANDBY = "standby"
POWER_OFF = "off"
