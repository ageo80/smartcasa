"""Tapparelle e basculanti del portale."""
from homeassistant.components.cover import CoverEntity, CoverEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import SmartCasaEntity, add_portal_entities


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Aggiunge le entità del portale."""
    add_portal_entities(hass, entry, async_add_entities, "cover", SmartCasaCover)


class SmartCasaCover(SmartCasaEntity, CoverEntity):
    """Tapparella o basculante."""

    _attr_supported_features = (
        CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE | CoverEntityFeature.STOP
    )

    @property
    def is_closed(self) -> bool | None:
        """None quando il portale non conosce la posizione."""
        return {"closed": True, "open": False}.get(self.item["stato"])

    async def async_open_cover(self, **kwargs) -> None:
        """Apre."""
        await self.command("open")

    async def async_close_cover(self, **kwargs) -> None:
        """Chiude."""
        await self.command("close")

    async def async_stop_cover(self, **kwargs) -> None:
        """Ferma."""
        await self.command("stop")
