"""Shared base for Clearview entities."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .const import DOMAIN


class ClearviewEntity(Entity):
    """A Clearview control. Its value lives in the config entry options."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, key: str) -> None:
        self.hass = hass
        self.entry = entry
        self.key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Clearview",
            manufacturer="Clearview UI",
            model="Clearview Custom theme",
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        from . import signal_updated

        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, signal_updated(self.entry.entry_id), self._handle_update
            )
        )

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()

    def set_option(self, value: object) -> None:
        """Save a new value; the update listener rewrites the theme."""
        self.hass.config_entries.async_update_entry(
            self.entry, options={**self.entry.options, self.key: value}
        )
