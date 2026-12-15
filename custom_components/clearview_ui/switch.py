"""Invert switch: light, tinted text on a near-black background."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_INVERT
from .entity import ClearviewEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([ClearviewInvert(hass, entry, CONF_INVERT)])


class ClearviewInvert(ClearviewEntity, SwitchEntity):
    _attr_icon = "mdi:invert-colors"

    @property
    def is_on(self) -> bool:
        return bool(self.entry.options.get(self.key, False))

    async def async_turn_on(self, **kwargs: Any) -> None:
        self.set_option(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        self.set_option(False)
