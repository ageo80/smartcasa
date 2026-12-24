"""SmartCasa Bridge: collega Home Assistant al portale SmartCasa."""
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.start import async_at_started

from .api import SmartCasaApi
from .bridge import SmartCasaBridge
from .const import POLL_INTERVAL


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Avvia il ponte."""
    conf = entry.data
    api = SmartCasaApi(hass, conf["server_url"], conf["token"], conf["api_key"])
    bridge = SmartCasaBridge(hass, entry, api)

    async def start(_hass: HomeAssistant) -> None:
        # Solo ad avvio completato: prima mancherebbero molte entità
        entry.async_on_unload(async_track_time_interval(hass, bridge.tick, POLL_INTERVAL))
        entry.async_create_background_task(hass, bridge.tick(), "smartcasa_avvio")

    entry.async_on_unload(hass.bus.async_listen(EVENT_STATE_CHANGED, bridge.state_changed))
    entry.async_on_unload(async_at_started(hass, start))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Ferma il ponte (timer e ascolto sono rimossi da async_on_unload)."""
    return True
