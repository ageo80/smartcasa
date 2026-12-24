"""Client HTTP per api_bridge.php."""
import asyncio

import aiohttp

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.json import json_bytes


class SmartCasaError(Exception):
    """Server non raggiungibile o risposta non valida."""


class SmartCasaAuthError(SmartCasaError):
    """Richiesta rifiutata dal portale (token o API key errati)."""


class SmartCasaApi:
    """Invia le richieste al portale."""

    def __init__(self, hass: HomeAssistant, server_url: str, token: str, api_key: str) -> None:
        self._session = async_get_clientsession(hass)
        self._url = f"{server_url.rstrip('/')}/api_bridge.php"
        self._auth = {"token": token, "api_key": api_key}

    async def send(self, payload: dict, timeout: int = 10) -> dict:
        """Invia un'azione e restituisce la risposta JSON."""
        try:
            async with self._session.post(
                self._url,
                # json_bytes gestisce anche date e set presenti negli attributi
                data=json_bytes({**payload, **self._auth}),
                headers={"Content-Type": "application/json"},
                timeout=aiohttp.ClientTimeout(total=timeout),
            ) as resp:
                if resp.status in (401, 403):
                    raise SmartCasaAuthError(f"accesso rifiutato (HTTP {resp.status})")
                if resp.status != 200:
                    raise SmartCasaError(f"HTTP {resp.status}")
                # content_type=None: PHP spesso risponde come text/html
                result = await resp.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
            raise SmartCasaError(f"{type(err).__name__}: {err}") from err
        if not isinstance(result, dict):
            raise SmartCasaError("la risposta non è un oggetto JSON")
        if result.get("status") == "error":
            raise SmartCasaAuthError(result.get("message", "richiesta rifiutata"))
        return result
