from custom_components.clearview_ui.palette import (
    BACKGROUNDS, CONTRAST, WEIGHTS, TEXT_SIZE_MAX, TEXT_SIZE_MIN, Settings,
    build_theme, preset_themes, to_yaml,
)
import yaml


def test_presets_pass_contrast():
    themes, problems = preset_themes()
    assert problems == []
    assert len(themes) == 20


def test_every_custom_combination_passes_contrast():
    for bg in BACKGROUNDS:
        for c in CONTRAST:
            for w in WEIGHTS:
                for size in (TEXT_SIZE_MIN, 130, TEXT_SIZE_MAX):
                    for inv in (False, True):
                        _, problems = build_theme(Settings(bg, size, w, c, inv))
                        assert problems == [], (bg, c, w, size, inv, problems)


def test_yaml_round_trips():
    themes, _ = preset_themes()
    assert yaml.safe_load(to_yaml(themes)) .keys() == themes.keys()


def test_size_is_clamped():
    theme, _ = build_theme(Settings(text_size=500))
    assert theme["ha-font-size-scale"] == "1.6"
