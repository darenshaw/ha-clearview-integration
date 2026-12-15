"""Text size slider."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_TEXT_SIZE
from .entity import ClearviewEntity
from .palette import TEXT_SIZE_MAX, TEXT_SIZE_MIN, TEXT_SIZE_STEP, Settings


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([ClearviewTextSize(hass, entry, CONF_TEXT_SIZE)])


class ClearviewTextSize(ClearviewEntity, NumberEntity):
    _attr_native_min_value = TEXT_SIZE_MIN
    _attr_native_max_value = TEXT_SIZE_MAX
    _attr_native_step = TEXT_SIZE_STEP
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_mode = NumberMode.SLIDER
    _attr_icon = "mdi:format-size"

    @property
    def native_value(self) -> float:
        return float(self.entry.options.get(self.key, Settings().text_size))

    async def async_set_native_value(self, value: float) -> None:
        self.set_option(int(round(value)))
