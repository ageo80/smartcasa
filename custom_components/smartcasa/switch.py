"""Luci e interruttori del portale."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import SmartCasaEntity, add_portal_entities


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Aggiunge le entità del portale."""
    add_portal_entities(hass, entry, async_add_entities, "switch", SmartCasaSwitch)


class SmartCasaSwitch(SmartCasaEntity, SwitchEntity):
    """Interruttore."""

    @property
    def is_on(self) -> bool:
        """Acceso."""
        return self.item["stato"] == "on"

    async def async_turn_on(self, **kwargs) -> None:
        """Accende."""
        await self.command("on")

    async def async_turn_off(self, **kwargs) -> None:
        """Spegne."""
        await self.command("off")
