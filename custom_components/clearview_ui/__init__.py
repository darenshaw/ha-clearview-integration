"""Clearview UI: on-screen controls for the Clearview themes."""

from __future__ import annotations

import logging
from datetime import timedelta
from pathlib import Path

from aiohttp import web

from homeassistant.components.http import HomeAssistantView
from homeassistant.components.http.auth import async_sign_path
from homeassistant.config import async_hass_config_yaml
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.dispatcher import async_dispatcher_send

from .const import (
    CONF_BACKGROUND,
    CONF_CONTRAST,
    CONF_INVERT,
    CONF_TEXT_SIZE,
    CONF_WEIGHT,
    CUSTOM_FILE,
    CUSTOM_THEME_NAME,
    DOMAIN,
    ISSUE_THEMES_NOT_LOADED,
    PRESETS_FILE,
    LEGACY_SWATCHES_DIR,
    SWATCHES_URL,
    THEMES_DIR,
)
from .palette import Settings, build_theme, preset_themes, swatches_svg, to_yaml

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.NUMBER, Platform.SELECT, Platform.SWITCH]

HEADER = (
    "# Written by the Clearview UI integration. Changes here are\n"
    "# overwritten: use Settings > Devices & services > Clearview UI instead.\n\n"
)

type ClearviewConfigEntry = ConfigEntry[ClearviewManager]


def settings_from_entry(entry: ConfigEntry) -> Settings:
    """Read the user's choices from the entry options, with safe defaults."""
    d = Settings()
    o = entry.options
    return Settings(
        background=o.get(CONF_BACKGROUND, d.background),
        text_size=int(o.get(CONF_TEXT_SIZE, d.text_size)),
        weight=o.get(CONF_WEIGHT, d.weight),
        contrast=o.get(CONF_CONTRAST, d.contrast),
        invert=bool(o.get(CONF_INVERT, d.invert)),
    )


class SwatchesView(HomeAssistantView):
    """The colour swatch picture. Needs a login (or a short-lived signed link)."""

    url = SWATCHES_URL
    name = "api:clearview_ui:swatches"
    requires_auth = True

    async def get(self, request: web.Request) -> web.Response:
        return web.Response(
            text=swatches_svg(),
            content_type="image/svg+xml",
            headers={"Cache-Control": "private, max-age=3600"},
        )


def async_swatches_url(hass: HomeAssistant) -> str:
    """Register the swatch view once and return a signed link valid for a day."""
    key = f"{DOMAIN}_swatches_view"
    if not hass.data.get(key):
        hass.http.register_view(SwatchesView())
        hass.data[key] = True
    return async_sign_path(hass, SWATCHES_URL, timedelta(days=1))


async def _async_remove_legacy_swatches(hass: HomeAssistant) -> None:
    """Version 1.1.0 put the swatches in the public www folder; remove them."""
    folder = Path(hass.config.path(LEGACY_SWATCHES_DIR))

    def _remove() -> None:
        (folder / "swatches.svg").unlink(missing_ok=True)
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()

    await hass.async_add_executor_job(_remove)


def signal_updated(entry_id: str) -> str:
    """Dispatcher signal sent when the settings change."""
    return f"{DOMAIN}_{entry_id}_updated"


def _is_ours(path: Path) -> bool:
    """Return True if this integration wrote the file (it starts with HEADER)."""
    return path.read_text(encoding="utf-8", errors="replace").startswith(HEADER)


class ClearviewManager:
    """Writes the theme files and asks Home Assistant to reload themes."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.themes_dir = Path(hass.config.path(THEMES_DIR))
        self._debouncer = Debouncer(
            hass,
            _LOGGER,
            cooldown=0.6,
            immediate=False,
            function=self._async_write_custom_and_reload,
        )

    @property
    def settings(self) -> Settings:
        return settings_from_entry(self.entry)

    def _write(self, filename: str, text: str) -> None:
        """Create the file, or update it only if this integration wrote it."""
        self.themes_dir.mkdir(exist_ok=True)
        path = self.themes_dir / filename
        if path.exists():
            if not _is_ours(path):
                _LOGGER.warning(
                    "Leaving %s unchanged because Clearview UI did not create it. "
                    "To let Clearview UI manage it, rename or delete the file, "
                    "then reload the integration",
                    path,
                )
                return
            if path.read_text(encoding="utf-8", errors="replace") == text:
                return
        tmp = path.with_suffix(".tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(path)

    def _custom_yaml(self) -> str:
        theme, problems = build_theme(self.settings)
        if problems:
            _LOGGER.warning("Clearview Custom contrast warnings: %s", problems)
        return to_yaml({CUSTOM_THEME_NAME: theme}, HEADER)

    async def async_setup(self) -> None:
        """Write all theme files once and reload."""
        presets, problems = preset_themes()
        if problems:
            _LOGGER.warning("Clearview preset contrast warnings: %s", problems)
        presets_yaml = to_yaml(presets, HEADER)
        custom_yaml = self._custom_yaml()

        def _write_all() -> None:
            self._write(PRESETS_FILE, presets_yaml)
            self._write(CUSTOM_FILE, custom_yaml)

        await _async_remove_legacy_swatches(self.hass)

        await self.hass.async_add_executor_job(_write_all)
        await self._async_reload()

    async def async_schedule_update(self) -> None:
        """Rewrite the custom theme soon (slider moves are grouped together)."""
        await self._debouncer.async_call()

    async def _async_write_custom_and_reload(self) -> None:
        text = self._custom_yaml()
        await self.hass.async_add_executor_job(self._write, CUSTOM_FILE, text)
        await self._async_reload()

    async def _async_reload(self) -> None:
        await self.hass.services.async_call(
            "frontend", "reload_themes", blocking=True
        )
        await self._async_check_loaded()

    async def _async_check_loaded(self) -> None:
        """Raise a repair if configuration.yaml does not load the themes folder."""
        try:
            conf = await async_hass_config_yaml(self.hass)
        except Exception:  # noqa: BLE001 - never block setup on this check
            return
        themes = (conf.get("frontend") or {}).get("themes") or {}
        if CUSTOM_THEME_NAME in themes:
            ir.async_delete_issue(self.hass, DOMAIN, ISSUE_THEMES_NOT_LOADED)
        else:
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                ISSUE_THEMES_NOT_LOADED,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key=ISSUE_THEMES_NOT_LOADED,
                learn_more_url=(
                    "https://github.com/darenshaw/ha-clearview-themes"
                    "#if-you-dont-see-the-themes"
                ),
            )

    def shutdown(self) -> None:
        self._debouncer.async_cancel()


async def async_setup_entry(hass: HomeAssistant, entry: ClearviewConfigEntry) -> bool:
    """Set up Clearview from a config entry."""
    manager = ClearviewManager(hass, entry)
    entry.runtime_data = manager
    await manager.async_setup()
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_options_updated(hass: HomeAssistant, entry: ClearviewConfigEntry) -> None:
    async_dispatcher_send(hass, signal_updated(entry.entry_id))
    await entry.runtime_data.async_schedule_update()


async def async_unload_entry(hass: HomeAssistant, entry: ClearviewConfigEntry) -> bool:
    """Unload Clearview."""
    entry.runtime_data.shutdown()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove the custom theme when the integration is deleted.

    The preset themes file is left in place so that anyone using a preset
    keeps it.
    """
    themes_dir = Path(hass.config.path(THEMES_DIR))

    def _remove() -> None:
        path = themes_dir / CUSTOM_FILE
        if path.exists() and _is_ours(path):
            path.unlink()

    await hass.async_add_executor_job(_remove)
    ir.async_delete_issue(hass, DOMAIN, ISSUE_THEMES_NOT_LOADED)
    await hass.services.async_call("frontend", "reload_themes", blocking=True)
