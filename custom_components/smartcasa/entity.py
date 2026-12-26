"""Base delle entità che rappresentano i dispositivi del portale."""
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .bridge import SmartCasaBridge
from .const import DOMAIN


class SmartCasaEntity(Entity):
    """Entità descritta dal portale."""

    _attr_should_poll = False
    _attr_has_entity_name = True

    def __init__(self, bridge: SmartCasaBridge, item: dict) -> None:
        self.bridge = bridge
        self._id = item["id"]
        self._last = item
        device = item["dispositivo"]
        self._attr_unique_id = f"{bridge.entry.entry_id}_{self._id}"
        self._attr_name = item.get("nome")
        self._attr_device_class = item.get("classe")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{bridge.entry.entry_id}_{device['id']}")},
            name=device["nome"],
            manufacturer="SmartCasa",
            model=device.get("modello"),
            sw_version=device.get("versione") or None,
        )

    @property
    def item(self) -> dict:
        """Ultima descrizione ricevuta."""
        self._last = self.bridge.devices.get(self._id, self._last)
        return self._last

    @property
    def available(self) -> bool:
        """Raggiungibili sia il portale sia la scheda."""
        return self.bridge.online and self._id in self.bridge.devices and bool(self.item["disponibile"])

    async def async_added_to_hass(self) -> None:
        """Si aggiorna a ogni risposta del portale."""
        self.async_on_remove(
            async_dispatcher_connect(self.hass, self.bridge.signal, self.async_write_ha_state)
        )

    async def command(self, name: str) -> None:
        """Invia un comando al dispositivo."""
        await self.bridge.device_command(self._id, name)


@callback
def add_portal_entities(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
    platform: str,
    factory: type[SmartCasaEntity],
) -> None:
    """Crea le entità quando compaiono nel portale, anche dopo l'avvio."""
    bridge: SmartCasaBridge = hass.data[DOMAIN][entry.entry_id]
    known: set[str] = set()

    @callback
    def update() -> None:
        present = {k for k, v in bridge.devices.items() if v["piattaforma"] == platform}
        known.intersection_update(present)
        new = present - known
        known.update(new)
        if new:
            async_add_entities([factory(bridge, bridge.devices[k]) for k in sorted(new)])

    entry.async_on_unload(async_dispatcher_connect(hass, bridge.signal, update))
    update()
