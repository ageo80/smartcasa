"""Portoni del portale."""
from homeassistant.components.lock import LockEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import SmartCasaEntity, add_portal_entities


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Aggiunge le entità del portale."""
    add_portal_entities(hass, entry, async_add_entities, "lock", SmartCasaLock)


class SmartCasaLock(SmartCasaEntity, LockEntity):
    """Chiavistello: si richiude da solo dopo l'apertura."""

    @property
    def is_locked(self) -> bool:
        """Chiuso."""
        return self.item["stato"] != "unlocked"

    async def async_unlock(self, **kwargs) -> None:
        """Apre."""
        await self.command("unlock")

    async def async_lock(self, **kwargs) -> None:
        """Chiude subito."""
        await self.command("lock")
