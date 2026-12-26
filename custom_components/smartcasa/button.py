"""Impulsi per i cancelli del portale."""
from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import SmartCasaEntity, add_portal_entities


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Aggiunge le entità del portale."""
    add_portal_entities(hass, entry, async_add_entities, "button", SmartCasaButton)


class SmartCasaButton(SmartCasaEntity, ButtonEntity):
    """Pulsante a impulso."""

    async def async_press(self) -> None:
        """Invia l'impulso."""
        await self.command("press")
