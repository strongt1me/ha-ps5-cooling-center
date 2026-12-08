"""Config flow for the PS5 Cooling and System Center integration."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components import network
from homeassistant.config_entries import ConfigFlow, ConfigEntry, OptionsFlow
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_SCAN_INTERVAL
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from . import ddp
from .const import (
    CONF_LANGUAGE,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    LANGUAGE_AUTO,
    LANGUAGES,
)
from .coordinator import Ps5CoolingCenterClient

def _address_schema(host: Any, port: int, default_host: str | None = None) -> vol.Schema:
    required = vol.Required(CONF_HOST, default=default_host) if default_host else vol.Required(CONF_HOST)
    return vol.Schema({required: host, vol.Required(CONF_PORT, default=port): int})


class Ps5CoolingCenterConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for PS5 Cooling and System Center."""

    VERSION = 1

    async def _async_found_consoles(self) -> list[dict[str, str]]:
        """Consoles answering a broadcast and not yet set up, as selector options."""
        addresses = [
            str(address)
            for address in await network.async_get_ipv4_broadcast_addresses(self.hass)
        ]
        configured = {e.data.get(CONF_HOST) for e in self._async_current_entries()}
        found = await ddp.async_discover(addresses)
        return [
            {"value": ip, "label": f"{fields.get('host-name') or 'PS5'} ({ip})"}
            for ip, fields in sorted(found.items())
            if ip not in configured
        ]

    async def _async_reachable(self, host: str, port: int) -> bool:
        client = Ps5CoolingCenterClient(self.hass, host, port)
        if await client.async_get_ddp() is not None:
            return True
        try:
            await client.async_get_status()
        except Exception:  # noqa: BLE001 - any failure means "not reachable"
            return False
        return True

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Offer the consoles found on the network, or take an address typed in."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input[CONF_PORT]

            self._async_abort_entries_match({CONF_HOST: host, CONF_PORT: port})

            if not await self._async_reachable(host, port):
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title=f"PS5 Cooling Center ({host})",
                    data={CONF_HOST: host, CONF_PORT: port},
                )

        host_field: Any = str
        if found := await self._async_found_consoles():
            host_field = SelectSelector(
                SelectSelectorConfig(
                    options=found,
                    custom_value=True,
                    mode=SelectSelectorMode.DROPDOWN,
                )
            )
        return self.async_show_form(
            step_id="user",
            data_schema=_address_schema(host_field, DEFAULT_PORT),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Change address or port of a console that is already set up."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input[CONF_PORT]
            if any(
                other.entry_id != entry.entry_id
                and other.data.get(CONF_HOST) == host
                and other.data.get(CONF_PORT) == port
                for other in self._async_current_entries()
            ):
                return self.async_abort(reason="already_configured")
            if not await self._async_reachable(host, port):
                errors["base"] = "cannot_connect"
            else:
                title = entry.title
                if title == f"PS5 Cooling Center ({entry.data[CONF_HOST]})":
                    title = f"PS5 Cooling Center ({host})"
                # The entry's update listener reloads it.
                self.hass.config_entries.async_update_entry(
                    entry, title=title, data={CONF_HOST: host, CONF_PORT: port}
                )
                return self.async_abort(reason="reconfigure_successful")

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_address_schema(str, entry.data[CONF_PORT], entry.data[CONF_HOST]),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return Ps5CoolingCenterOptionsFlow(config_entry)


class Ps5CoolingCenterOptionsFlow(OptionsFlow):
    """Let the user change the poll interval after setup."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        self._config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        options = self._config_entry.options
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                ): vol.All(int, vol.Range(min=2, max=300)),
                vol.Required(
                    CONF_LANGUAGE,
                    default=options.get(CONF_LANGUAGE, LANGUAGE_AUTO),
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=LANGUAGES,
                        translation_key=CONF_LANGUAGE,
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
