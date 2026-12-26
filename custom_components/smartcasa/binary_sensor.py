"""Contatti e presenze del portale."""
from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import SmartCasaEntity, add_portal_entities


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Aggiunge le entità del portale."""
    add_portal_entities(hass, entry, async_add_entities, "binary_sensor", SmartCasaBinarySensor)


class SmartCasaBinarySensor(SmartCasaEntity, BinarySensorEntity):
    """Contatto o sensore di presenza."""

    @property
    def is_on(self) -> bool:
        """Aperto, oppure movimento rilevato."""
        return self.item["stato"] == "on"
