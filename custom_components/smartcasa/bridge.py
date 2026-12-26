"""Sincronizzazione tra Home Assistant e il portale SmartCasa."""
import asyncio
import logging
import time

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send

from .api import SmartCasaApi, SmartCasaError
from .const import (
    COMMAND_TIMEOUT,
    DOMAIN,
    FAST_PERIOD,
    POLL_DEFAULT,
    POLL_MAX,
    POLL_MIN,
    SYNC_INTERVAL,
    SYNC_RETRY,
)

_LOGGER = logging.getLogger(__name__)


class SmartCasaBridge:
    """Ponte per una singola installazione."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: SmartCasaApi) -> None:
        self.hass = hass
        self.entry = entry
        self.api = api
        self.allowed: set[str] = set()
        # Dispositivi del portale: id -> descrizione ricevuta
        self.devices: dict[str, dict] = {}
        self.signal = f"{DOMAIN}_{entry.entry_id}"
        self._interval = POLL_DEFAULT
        self._fast_until = 0.0
        self._wake = asyncio.Event()
        self._next_sync = 0.0
        self._signature: str | None = None
        self._online = True
        self._sending = False
        self._pending: dict[str, State] = {}

    @property
    def online(self) -> bool:
        """Il portale risponde."""
        return self._online

    async def run(self) -> None:
        """Ciclo continuo, fermato da Home Assistant quando l'integrazione si chiude."""
        while True:
            self._wake.clear()
            try:
                await self.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Errore imprevisto nel ciclo SmartCasa")
            fast = time.monotonic() < self._fast_until
            try:
                async with asyncio.timeout(POLL_MIN if fast else self._interval):
                    await self._wake.wait()
            except TimeoutError:
                pass

    async def _send(self, payload: dict, timeout: int = 10) -> dict | None:
        """Invia al server, segnalando nel log solo i cambi di stato."""
        try:
            result = await self.api.send(payload, timeout)
        except SmartCasaError as err:
            if self._online:
                _LOGGER.error("Server SmartCasa non disponibile: %s", err)
            self._set_online(False)
            return None
        if not self._online:
            _LOGGER.info("Server SmartCasa di nuovo raggiungibile")
        self._set_online(True)
        return result

    @callback
    def _set_online(self, online: bool) -> None:
        if online != self._online:
            self._online = online
            async_dispatcher_send(self.hass, self.signal)

    async def tick(self) -> None:
        """Sincronizza se serve, poi scambia comandi e stati."""
        if time.monotonic() >= self._next_sync:
            await self._sync()
        await self._poll()

    def _is_own(self, entity_id: str) -> bool:
        """Entità creata da questa integrazione: rimandarla al portale creerebbe un doppione."""
        entry = er.async_get(self.hass).async_get(entity_id)
        return entry is not None and entry.platform == DOMAIN

    async def _sync(self) -> None:
        entities = [
            {
                "entity_id": state.entity_id,
                "friendly_name": state.attributes.get("friendly_name", state.entity_id),
                "state": state.state,
                "unit": state.attributes.get("unit_of_measurement", ""),
            }
            for state in self.hass.states.async_all()
            if not self._is_own(state.entity_id)
        ]
        response = await self._send({"action": "sync_entities", "entities": entities}, 30)
        ok = response is not None and "allowed_entities" in response
        if ok:
            self.allowed = set(response["allowed_entities"] or [])
            self._signature = response.get("firma")
            _LOGGER.debug("Inviate %d entità, autorizzate %d", len(entities), len(self.allowed))
        self._next_sync = time.monotonic() + (SYNC_INTERVAL if ok else SYNC_RETRY)

    async def _poll(self) -> None:
        response = await self._send({"action": "poll_commands", "portale": True})
        if not response or response.get("status") != "success":
            return
        self._interval = min(max(int(response.get("intervallo") or POLL_DEFAULT), POLL_MIN), POLL_MAX)
        if isinstance(response.get("dispositivi"), list):
            self._apply_devices(response["dispositivi"])
        if response.get("firma") != self._signature:
            # Autorizzazioni cambiate nel portale: rileggile prima di eseguire
            await self._sync()
        for command in response.get("commands") or []:
            # Un comando errato non deve bloccare i successivi
            try:
                message = await self._execute(command)
                success = True
            except Exception as err:  # noqa: BLE001
                _LOGGER.error("Comando SmartCasa non eseguito (%s): %s", command, err)
                message = str(err) or type(err).__name__
                success = False
            if response.get("conferme"):
                await self._send(
                    {
                        "action": "command_result",
                        "id": command.get("id"),
                        "success": success,
                        "message": message,
                    }
                )

    @callback
    def _apply_devices(self, items: list[dict]) -> None:
        """Aggiorna le entità dei dispositivi del portale e toglie quelle eliminate."""
        self.devices = {item["id"]: item for item in items}
        entities = er.async_get(self.hass)
        for entity in er.async_entries_for_config_entry(entities, self.entry.entry_id):
            if entity.unique_id.removeprefix(f"{self.entry.entry_id}_") not in self.devices:
                entities.async_remove(entity.entity_id)
        registry = dr.async_get(self.hass)
        for device in dr.async_entries_for_config_entry(registry, self.entry.entry_id):
            if not er.async_entries_for_device(entities, device.id, include_disabled_entities=True):
                registry.async_remove_device(device.id)
        async_dispatcher_send(self.hass, self.signal)

    async def device_command(self, device_id: str, command: str) -> None:
        """Comanda un dispositivo del portale da Home Assistant."""
        try:
            await self.api.send(
                {"action": "portal_command", "dispositivo": device_id, "comando": command}
            )
        except SmartCasaError as err:
            raise HomeAssistantError(f"SmartCasa: {err}") from err
        # Controlla subito e spesso, per mostrare presto il nuovo stato
        self._fast_until = time.monotonic() + FAST_PERIOD
        self._wake.set()

    async def _execute(self, command: dict) -> str:
        """Esegue un comando e ne restituisce l'esito."""
        entity_id = command["entity_id"]
        domain, service = command["service"].split(".", 1)
        if entity_id not in self.allowed:
            raise ValueError(f"{entity_id} non è autorizzata")
        if domain not in (entity_id.split(".", 1)[0], "homeassistant"):
            raise ValueError(f"{domain}.{service} non è consentito su {entity_id}")
        data = {**(command.get("payload") or {}), "entity_id": entity_id}
        task = self.hass.async_create_task(
            self.hass.services.async_call(domain, service, data, blocking=True)
        )
        # Uno script lungo prosegue da solo, senza fermare gli altri comandi
        done, _ = await asyncio.wait({task}, timeout=COMMAND_TIMEOUT)
        if not done:
            return "avviato, ancora in esecuzione"
        task.result()
        return "eseguito"

    @callback
    def state_changed(self, event: Event) -> None:
        """Accoda l'ultimo stato delle entità autorizzate."""
        state = event.data.get("new_state")
        if state is None or state.entity_id not in self.allowed:
            return
        self._pending[state.entity_id] = state
        if not self._sending:
            self._sending = True
            self.entry.async_create_background_task(
                self.hass, self._flush(), "smartcasa_invio_stati"
            )

    async def _flush(self) -> None:
        """Invia gli stati uno alla volta, così arrivano in ordine."""
        try:
            while self._pending:
                entity_id = next(iter(self._pending))
                state = self._pending.pop(entity_id)
                await self._send(
                    {
                        "action": "update_state",
                        "entity_id": entity_id,
                        "state": state.state,
                            }
                )
        finally:
            self._sending = False
