from pathlib import Path
from unittest.mock import patch

import yaml
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from pytest_homeassistant_custom_component.common import async_fire_time_changed
from homeassistant.util import dt as dt_util
from datetime import timedelta

from custom_components.clearview_ui import HEADER
from custom_components.clearview_ui.const import DOMAIN

USER_INPUT = {"background": "Pale Blue", "invert": False, "text_size": 120, "weight": "Medium", "contrast": "Soft"}


async def _setup(hass: HomeAssistant, themes_configured: bool):
    reloads = []

    async def fake_reload(call):
        reloads.append(call)

    hass.services.async_register("frontend", "reload_themes", fake_reload)

    async def fake_conf(_hass):
        if not themes_configured:
            return {}
        themes = {}
        d = Path(hass.config.path("themes"))
        for f in d.glob("*.yaml"):
            themes.update(yaml.safe_load(f.read_text()))
        return {"frontend": {"themes": themes}}

    with patch("custom_components.clearview_ui.async_hass_config_yaml", fake_conf), \
         patch("homeassistant.components.frontend.async_setup", return_value=True):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
        assert result["type"] == "form"
        result = await hass.config_entries.flow.async_configure(result["flow_id"], USER_INPUT)
        assert result["type"] == "create_entry"
        await hass.async_block_till_done()
    return reloads, fake_conf


async def test_setup_writes_themes_and_entities(hass: HomeAssistant, tmp_path):
    hass.config.config_dir = str(tmp_path)
    reloads, _ = await _setup(hass, True)
    custom = yaml.safe_load((tmp_path / "themes" / "clearview-custom.yaml").read_text())
    presets = yaml.safe_load((tmp_path / "themes" / "clearview-themes.yaml").read_text())
    assert custom["Clearview Custom"]["primary-background-color"] == "#DCE8F1"
    assert custom["Clearview Custom"]["ha-font-size-scale"] == "1.2"
    assert len(presets) == 20
    assert reloads
    assert hass.states.get("select.clearview_background_colour").state == "Pale Blue"
    assert hass.states.get("number.clearview_text_size").state == "120.0"
    assert hass.states.get("select.clearview_text_weight").state == "Medium"
    assert hass.states.get("select.clearview_contrast").state == "Soft"
    assert hass.states.get("switch.clearview_invert").state == "off"
    assert not (tmp_path / "www").exists()  # nothing public is written
    assert ir.async_get(hass).async_get_issue(DOMAIN, "themes_not_loaded") is None


async def test_changing_entity_rewrites_theme(hass: HomeAssistant, tmp_path):
    hass.config.config_dir = str(tmp_path)
    _, fake_conf = await _setup(hass, True)
    with patch("custom_components.clearview_ui.async_hass_config_yaml", fake_conf):
        await hass.services.async_call("select", "select_option",
            {"entity_id": "select.clearview_background_colour", "option": "Calm Dark"}, blocking=True)
        await hass.services.async_call("number", "set_value",
            {"entity_id": "number.clearview_text_size", "value": 150}, blocking=True)
        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=2))
        await hass.async_block_till_done()
    custom = yaml.safe_load((tmp_path / "themes" / "clearview-custom.yaml").read_text())["Clearview Custom"]
    assert custom["primary-background-color"] == "#22272B"
    assert custom["modes"] == {"dark": {}}
    assert custom["ha-font-size-scale"] == "1.5"
    assert hass.states.get("select.clearview_background_colour").state == "Calm Dark"


async def test_repair_when_themes_folder_not_loaded(hass: HomeAssistant, tmp_path):
    hass.config.config_dir = str(tmp_path)
    await _setup(hass, False)
    assert ir.async_get(hass).async_get_issue(DOMAIN, "themes_not_loaded") is not None


async def test_options_flow(hass: HomeAssistant, tmp_path):
    hass.config.config_dir = str(tmp_path)
    _, fake_conf = await _setup(hass, True)
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    with patch("custom_components.clearview_ui.async_hass_config_yaml", fake_conf):
        result = await hass.config_entries.options.async_init(entry.entry_id)
        result = await hass.config_entries.options.async_configure(result["flow_id"], {**USER_INPUT, "contrast": "Strong"})
        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=2))
        await hass.async_block_till_done()
    custom = yaml.safe_load((tmp_path / "themes" / "clearview-custom.yaml").read_text())["Clearview Custom"]
    assert custom["primary-text-color"] == "#161A1E"


async def test_remove_keeps_presets(hass: HomeAssistant, tmp_path):
    hass.config.config_dir = str(tmp_path)
    _, fake_conf = await _setup(hass, True)
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert not (tmp_path / "themes" / "clearview-custom.yaml").exists()
    assert (tmp_path / "themes" / "clearview-themes.yaml").exists()


async def test_invert_switch(hass: HomeAssistant, tmp_path):
    hass.config.config_dir = str(tmp_path)
    _, fake_conf = await _setup(hass, True)
    with patch("custom_components.clearview_ui.async_hass_config_yaml", fake_conf):
        await hass.services.async_call("switch", "turn_on",
            {"entity_id": "switch.clearview_invert"}, blocking=True)
        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=2))
        await hass.async_block_till_done()
    custom = yaml.safe_load((tmp_path / "themes" / "clearview-custom.yaml").read_text())["Clearview Custom"]
    assert custom["modes"] == {"dark": {}}
    assert custom["primary-text-color"] == "#DCE8F1"
    assert hass.states.get("switch.clearview_invert").state == "on"


async def test_swatches_need_login(hass: HomeAssistant, tmp_path, hass_client_no_auth):
    from homeassistant.setup import async_setup_component
    from custom_components.clearview_ui import async_swatches_url

    hass.config.config_dir = str(tmp_path)
    assert await async_setup_component(hass, "http", {})
    signed = async_swatches_url(hass)
    client = await hass_client_no_auth()
    resp = await client.get("/api/clearview_ui/swatches.svg")
    assert resp.status == 401
    resp = await client.get(signed)
    assert resp.status == 200
    assert (await resp.text()).startswith("<svg")


async def test_old_public_swatches_removed(hass: HomeAssistant, tmp_path):
    hass.config.config_dir = str(tmp_path)
    old = tmp_path / "www" / "clearview_ui"
    old.mkdir(parents=True)
    (old / "swatches.svg").write_text("<svg/>")
    await _setup(hass, True)
    assert not old.exists()
    assert (tmp_path / "www").exists()


async def test_user_files_are_left_alone(hass: HomeAssistant, tmp_path, caplog):
    """Theme files we did not write survive setup, edits and removal."""
    hass.config.config_dir = str(tmp_path)
    themes = tmp_path / "themes"
    themes.mkdir()
    mine = b'# caf\xe9 colours\n"Clearview Cream":\n  primary-color: "#123456"\n'
    for name in ("clearview-themes.yaml", "clearview-custom.yaml"):
        (themes / name).write_bytes(mine)
    await _setup(hass, False)
    assert "clearview-themes.yaml unchanged" in caplog.text
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    for name in ("clearview-themes.yaml", "clearview-custom.yaml"):
        assert (themes / name).read_bytes() == mine


async def test_our_outdated_file_is_updated(hass: HomeAssistant, tmp_path):
    """A file that starts with our header is brought up to date."""
    hass.config.config_dir = str(tmp_path)
    themes = tmp_path / "themes"
    themes.mkdir()
    presets = themes / "clearview-themes.yaml"
    presets.write_text(HEADER + '"Old theme":\n  primary-color: "#123456"\n')
    await _setup(hass, True)
    assert len(yaml.safe_load(presets.read_text())) == 20
