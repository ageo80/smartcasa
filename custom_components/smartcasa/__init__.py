"""SmartCasa Bridge: collega Home Assistant al portale SmartCasa nei due sensi."""
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import HomeAssistant
from homeassistant.helpers.start import async_at_started

from .api import SmartCasaApi
from .bridge import SmartCasaBridge
from .const import DOMAIN, PLATFORMS


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Avvia il ponte."""
    conf = entry.data
    api = SmartCasaApi(hass, conf["server_url"], conf["token"], conf["api_key"])
    bridge = SmartCasaBridge(hass, entry, api)
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = bridge
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    async def start(_hass: HomeAssistant) -> None:
        # Solo ad avvio completato: prima mancherebbero molte entità
        entry.async_create_background_task(hass, bridge.run(), "smartcasa_ciclo")

    entry.async_on_unload(hass.bus.async_listen(EVENT_STATE_CHANGED, bridge.state_changed))
    entry.async_on_unload(async_at_started(hass, start))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Ferma il ponte (il ciclo e l'ascolto si chiudono con l'integrazione)."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unloaded
