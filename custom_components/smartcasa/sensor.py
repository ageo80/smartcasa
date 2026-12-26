"""Temperature e umidità del portale."""
from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import SmartCasaEntity, add_portal_entities


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Aggiunge le entità del portale."""
    add_portal_entities(hass, entry, async_add_entities, "sensor", SmartCasaSensor)


class SmartCasaSensor(SmartCasaEntity, SensorEntity):
    """Misura."""

    _attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> float:
        """Valore letto dalla scheda."""
        return self.item["stato"]

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Unità di misura."""
        return self.item.get("unita")
