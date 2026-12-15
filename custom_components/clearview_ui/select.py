"""Background, text weight and contrast pickers."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_BACKGROUND, CONF_CONTRAST, CONF_WEIGHT
from .entity import ClearviewEntity
from .palette import BACKGROUNDS, CONTRAST, WEIGHTS, Settings

OPTIONS = {
    CONF_BACKGROUND: (BACKGROUNDS, "mdi:palette"),
    CONF_WEIGHT: (list(WEIGHTS), "mdi:format-bold"),
    CONF_CONTRAST: (list(CONTRAST), "mdi:contrast-circle"),
}


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities(ClearviewSelect(hass, entry, key) for key in OPTIONS)


class ClearviewSelect(ClearviewEntity, SelectEntity):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, key: str) -> None:
        super().__init__(hass, entry, key)
        self._attr_options, self._attr_icon = OPTIONS[key]

    @property
    def current_option(self) -> str:
        return self.entry.options.get(self.key, getattr(Settings(), self.key))

    async def async_select_option(self, option: str) -> None:
        self.set_option(option)
