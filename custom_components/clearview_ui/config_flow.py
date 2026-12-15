"""Config and options flow for Clearview UI."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_BACKGROUND,
    CONF_CONTRAST,
    CONF_INVERT,
    CONF_TEXT_SIZE,
    CONF_WEIGHT,
    DOMAIN,
)
from .palette import (
    BACKGROUNDS,
    CONTRAST,
    TEXT_SIZE_MAX,
    TEXT_SIZE_MIN,
    TEXT_SIZE_STEP,
    WEIGHTS,
    Settings,
)


def settings_schema(current: dict[str, Any]) -> vol.Schema:
    """Form with the four Clearview choices, pre-filled with current values."""
    d = Settings()
    return vol.Schema(
        {
            vol.Required(
                CONF_BACKGROUND, default=current.get(CONF_BACKGROUND, d.background)
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=BACKGROUNDS, mode=selector.SelectSelectorMode.LIST
                )
            ),
            vol.Required(
                CONF_INVERT, default=current.get(CONF_INVERT, d.invert)
            ): selector.BooleanSelector(),
            vol.Required(
                CONF_TEXT_SIZE, default=current.get(CONF_TEXT_SIZE, d.text_size)
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=TEXT_SIZE_MIN,
                    max=TEXT_SIZE_MAX,
                    step=TEXT_SIZE_STEP,
                    unit_of_measurement="%",
                    mode=selector.NumberSelectorMode.SLIDER,
                )
            ),
            vol.Required(
                CONF_WEIGHT, default=current.get(CONF_WEIGHT, d.weight)
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=list(WEIGHTS), mode=selector.SelectSelectorMode.LIST
                )
            ),
            vol.Required(
                CONF_CONTRAST, default=current.get(CONF_CONTRAST, d.contrast)
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=list(CONTRAST), mode=selector.SelectSelectorMode.LIST
                )
            ),
        }
    )


def clean(user_input: dict[str, Any]) -> dict[str, Any]:
    return {**user_input, CONF_TEXT_SIZE: int(user_input[CONF_TEXT_SIZE])}


class ClearviewConfigFlow(ConfigFlow, domain=DOMAIN):
    """One step: pick your starting look, then press Submit."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(
                title="Clearview UI", data={}, options=clean(user_input)
            )
        from . import async_swatches_url

        return self.async_show_form(
            step_id="user",
            data_schema=settings_schema({}),
            description_placeholders={"swatches_url": async_swatches_url(self.hass)},
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return ClearviewOptionsFlow()


class ClearviewOptionsFlow(OptionsFlow):
    """Change the Clearview Custom theme from Settings."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=clean(user_input))
        from . import async_swatches_url

        return self.async_show_form(
            step_id="init",
            data_schema=settings_schema(dict(self.config_entry.options)),
            description_placeholders={"swatches_url": async_swatches_url(self.hass)},
        )
