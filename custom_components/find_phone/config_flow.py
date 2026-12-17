"""Configuração pela interface."""
from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers import selector

from .const import CONF_NOTIFY, CONF_PLATFORM, CONF_UUID, DOMAIN


class FindPhoneFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        services = sorted(s for s in self.hass.services.async_services().get("notify", {})
                          if s.startswith("mobile_app_"))
        if user_input is not None:
            uuid = user_input.get(CONF_UUID, "").strip().replace("-", "")
            if uuid and len(uuid) != 32:
                errors[CONF_UUID] = "uuid_invalido"
            else:
                await self.async_set_unique_id(user_input[CONF_NOTIFY])
                self._abort_if_unique_id_configured()
                user_input[CONF_UUID] = uuid
                return self.async_create_entry(title=user_input["name"], data=user_input)
        schema = vol.Schema({
            vol.Required("name"): str,
            vol.Required(CONF_NOTIFY): selector.SelectSelector(
                selector.SelectSelectorConfig(options=services, mode="dropdown")),
            vol.Required(CONF_PLATFORM, default="android"): selector.SelectSelector(
                selector.SelectSelectorConfig(options=["android", "ios"], mode="list")),
            vol.Optional(CONF_UUID, default=""): str,
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
