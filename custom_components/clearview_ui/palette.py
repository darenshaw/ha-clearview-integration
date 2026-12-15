"""Clearview colour palette and theme builder.

This is a copy of tools/palette.py in ha-clearview-themes. Keep the two the same.

Pure Python with no Home Assistant imports, so tools/generate.py can use it
too. Every colour pair is checked against WCAG contrast targets.
"""

from __future__ import annotations

from dataclasses import dataclass

FONT = (
    "'Atkinson Hyperlegible', 'Lexend', Verdana, Tahoma, 'Segoe UI', Arial, sans-serif"
)

# name: (page background, card background, header/sidebar, divider)
LIGHT_TINTS: dict[str, tuple[str, str, str, str]] = {
    "Cream": ("#F3ECD7", "#FAF6EA", "#E6DCBE", "#D8CDAE"),
    "Pale Blue": ("#DCE8F1", "#EEF4F9", "#C7D9E7", "#B9CCDB"),
    "Pale Green": ("#DDEBDA", "#EEF6EC", "#C8DEC3", "#B8CFB3"),
    "Peach": ("#F5E1D2", "#FBF0E7", "#EDCDB6", "#DDBFA8"),
    "Lilac": ("#E7E1EF", "#F3F0F8", "#D6CCE3", "#C8BED6"),
    "Rose": ("#F4DFE3", "#FBEFF1", "#EACBD2", "#DBBAC2"),
    "Aqua": ("#D7EDEC", "#ECF7F6", "#C0E0DE", "#AFD0CE"),
    "Yellow": ("#F6F0C4", "#FBF8E2", "#EBE2A6", "#DAD198"),
    "Grey": ("#E4E4E2", "#F2F2F0", "#D2D2CF", "#C3C3C0"),
}
DARK_TINT = ("#22272B", "#2C3237", "#1B1F22", "#3D454B")
DARK_NAME = "Calm Dark"
BACKGROUNDS: list[str] = [*LIGHT_TINTS, DARK_NAME]

# Muted, colour-blind aware state colours (after Okabe-Ito).
LIGHT_PAL = {
    "accent": "#285B74",
    "active": "#8F5A00",
    "success": "#2B7461",
    "warning": "#8F6200",
    "error": "#93391F",
    "info": "#285B74",
    "off": "#5F676E",
}
DARK_PAL = {
    "accent": "#8EC3DB",
    "active": "#E7B65C",
    "success": "#7CC4AC",
    "warning": "#E2BE6E",
    "error": "#E59A85",
    "info": "#8EC3DB",
    "off": "#A4ABB1",
}

# contrast: (light text, light secondary, dark text, dark secondary)
CONTRAST: dict[str, tuple[str, str, str, str]] = {
    "Soft": ("#2E3338", "#4E555B", "#E8E3D8", "#BDB8AD"),
    "Strong": ("#161A1E", "#30363C", "#F4EFE4", "#D6D1C6"),
}
# weight: (normal, medium, bold)
WEIGHTS: dict[str, tuple[int, int, int]] = {
    "Regular": (400, 500, 600),
    "Medium": (500, 600, 700),
    "Bold": (600, 700, 800),
}

TEXT_SIZE_MIN = 100
TEXT_SIZE_MAX = 160
TEXT_SIZE_STEP = 5


@dataclass(frozen=True)
class Settings:
    """User choices for one theme."""

    background: str = "Cream"
    text_size: int = 110  # percent
    weight: str = "Regular"
    contrast: str = "Soft"


def _lum(hex_colour: str) -> float:
    h = hex_colour.lstrip("#")
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast_ratio(a: str, b: str) -> float:
    """WCAG 2 contrast ratio between two hex colours."""
    la, lb = sorted([_lum(a), _lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def build_theme(
    s: Settings, tile_sizes: tuple[int, int] | None = None
) -> tuple[dict[str, object], list[str]]:
    """Return (theme variables, contrast problems) for the given settings."""
    is_dark = s.background == DARK_NAME
    bg, card, header, div = DARK_TINT if is_dark else LIGHT_TINTS[s.background]
    pal = DARK_PAL if is_dark else LIGHT_PAL
    t_light, sec_light, t_dark, sec_dark = CONTRAST[s.contrast]
    text, sec = (t_dark, sec_dark) if is_dark else (t_light, sec_light)
    w_norm, w_med, w_bold = WEIGHTS[s.weight]
    size = max(TEXT_SIZE_MIN, min(TEXT_SIZE_MAX, int(s.text_size)))
    scale = size / 100
    tile1, tile2 = tile_sizes or (round(16 * scale), round(14 * scale))

    problems: list[str] = []
    checks = [
        ("text", text, 7.0),
        ("secondary text", sec, 4.5),
        ("accent", pal["accent"], 4.5),
        ("active", pal["active"], 3.0),
        ("error", pal["error"], 4.5),
        ("success", pal["success"], 3.0),
        ("warning", pal["warning"], 3.0),
        ("off", pal["off"], 3.0),
    ]
    for label, fg, minimum in checks:
        for where, back in (("page", bg), ("card", card), ("header", header)):
            ratio = contrast_ratio(fg, back)
            if ratio < minimum:
                problems.append(f"{label} on {where}: {ratio:.2f} < {minimum}")

    def q(v: object) -> str:
        return str(v)

    theme: dict[str, object] = {
        "modes": {"dark": {}} if is_dark else {"light": {}},
        "ha-font-family-body": FONT,
        "ha-font-family-heading": FONT,
        "ha-font-size-scale": q(round(scale, 2)),
        "ha-font-weight-normal": q(w_norm),
        "ha-font-weight-medium": q(w_med),
        "ha-font-weight-bold": q(w_bold),
        "ha-line-height-normal": "1.6",
        "ha-tile-info-primary-font-size": f"{tile1}px",
        "ha-tile-info-secondary-font-size": f"{tile2}px",
        "primary-background-color": bg,
        "secondary-background-color": header,
        "lovelace-background": bg,
        "card-background-color": card,
        "ha-card-background": card,
        "ha-card-border-radius": "16px",
        "ha-card-border-width": "1px",
        "ha-card-border-color": div,
        "ha-card-box-shadow": "none",
        "divider-color": div,
        "primary-text-color": text,
        "secondary-text-color": sec,
        "text-primary-color": bg if is_dark else "#FFFFFF",
        "disabled-text-color": pal["off"],
        "primary-color": pal["accent"],
        "accent-color": pal["active"],
        "app-header-background-color": header,
        "app-header-text-color": text,
        "sidebar-background-color": header,
        "sidebar-text-color": text,
        "sidebar-icon-color": sec,
        "sidebar-selected-text-color": pal["accent"],
        "sidebar-selected-icon-color": pal["accent"],
        "state-icon-color": pal["off"],
        "state-icon-active-color": pal["active"],
        "state-active-color": pal["active"],
        "state-inactive-color": pal["off"],
        "state-unavailable-color": pal["off"],
        "state-on-color": pal["active"],
        "state-off-color": pal["off"],
        "state-light-active-color": pal["active"],
        "state-switch-active-color": pal["accent"],
        "state-climate-heat-color": pal["error"],
        "state-climate-cool-color": pal["accent"],
        "error-color": pal["error"],
        "warning-color": pal["warning"],
        "success-color": pal["success"],
        "info-color": pal["info"],
        "switch-checked-color": pal["accent"],
        "switch-checked-button-color": pal["accent"],
        "switch-checked-track-color": pal["accent"],
        "input-fill-color": card,
        "ha-color-form-background": card,
        "mdc-theme-primary": pal["accent"],
        "markdown-code-background-color": header,
        "code-editor-background-color": card,
        "paper-dialog-background-color": card,
        "mdc-theme-surface": card,
    }
    return theme, problems


# Preset strengths: (name suffix, size %, weight, contrast, tile sizes)
PRESETS = [
    ("", 110, "Regular", "Soft", (17, 15)),
    (" Large", 130, "Medium", "Strong", (21, 18)),
]


def preset_themes() -> tuple[dict[str, dict[str, object]], list[str]]:
    """Return all preset themes keyed by name, plus any contrast problems."""
    themes: dict[str, dict[str, object]] = {}
    problems: list[str] = []
    for suffix, size, weight, contrast, tiles in PRESETS:
        for bg in BACKGROUNDS:
            name = f"Clearview {bg}{suffix}"
            t, p = build_theme(Settings(bg, size, weight, contrast), tiles)
            themes[name] = t
            problems += [f"{name}: {x}" for x in p]
    return themes, problems


def to_yaml(themes: dict[str, dict[str, object]], header: str = "") -> str:
    """Serialise themes in the same simple layout the hand-made file uses."""
    blocks = []
    for name, theme in themes.items():
        lines = [f'"{name}":']
        for key, value in theme.items():
            if key == "modes":
                mode = next(iter(value))  # type: ignore[arg-type]
                lines.append(f"  modes:\n    {mode}: {{}}")
            elif value == "none":
                lines.append(f"  {key}: none")
            else:
                lines.append(f'  {key}: "{value}"')
        blocks.append("\n".join(lines))
    return header + "\n\n".join(blocks) + "\n"
