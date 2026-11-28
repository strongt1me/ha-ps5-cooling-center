"""Constants for the PS5 Cooling and System Center integration."""

DOMAIN = "ps5_cooling_center"

DEFAULT_PORT = 8086
DEFAULT_SCAN_INTERVAL = 10

STATUS_PATH = "/api/v1/status"
POWER_PATH = "/api/v1/power"

DDP_PORT = 9302
DDP_PROTOCOL_VERSION = "00030010"

CONF_LANGUAGE = "language"
LANGUAGE_AUTO = "auto"
LANGUAGES = [LANGUAGE_AUTO, "de", "en"]

POWER_ON = "on"
POWER_STANDBY = "standby"
POWER_OFF = "off"
