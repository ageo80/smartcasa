"""Configurazione di SmartCasa Bridge dall'interfaccia."""
from urllib.parse import urlparse

import voluptuous as vol

from homeassistant import config_entries

from .api import SmartCasaApi, SmartCasaAuthError, SmartCasaError
from .const import DOMAIN


class SmartCasaConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Gestisce la configurazione iniziale via UI."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Chiede i dati del portale e verifica che funzionino."""
        errors = {}
        if user_input is not None:
            self._async_abort_entries_match({"token": user_input["token"]})
            parsed = urlparse(user_input["server_url"])
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                errors["server_url"] = "invalid_url"
            else:
                api = SmartCasaApi(
                    self.hass, user_input["server_url"], user_input["token"], user_input["api_key"]
                )
                try:
                    response = await api.send({"action": "poll_commands"})
                except SmartCasaAuthError:
                    errors["base"] = "invalid_auth"
                except SmartCasaError:
                    errors["base"] = "cannot_connect"
                else:
                    if response.get("status") == "success":
                        return self.async_create_entry(
                            title=user_input["nome_casa"], data=user_input
                        )
                    errors["base"] = "invalid_auth"

        schema = vol.Schema(
            {
                vol.Required("nome_casa", default="Casa Mia"): str,
                vol.Required("server_url", default="https://tuosito.it"): str,
                vol.Required("token"): str,
                vol.Required("api_key"): str,
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )
