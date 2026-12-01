import json
import os
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
# Git internals, planning scratch and git-ignored tooling output.
SKIP_DIRS = {".git", ".superpowers", ".venv", ".pytest_cache", "__pycache__"}
THEME_PATH = ROOT / "themes/boberopia.yaml"
# The cards repo, checked out next to this one, holds the palette source of truth.
PALETTE_TS = ROOT.parent / "boberopia-cards/src/shared/palette.ts"
FONT_KEYS = (
    "ha-font-family-body",
    "ha-font-family-heading",
    "ha-font-family-longform",
    "primary-font-family",
    "paper-font-common-base_-_font-family",
    "mdc-typography-font-family",
)

with THEME_PATH.open() as _f:
    THEME = yaml.safe_load(_f)

T = THEME["Boberopia"]
LIGHT = T["modes"]["light"]


def kebab(token):
    return re.sub(r"[A-Z]", lambda m: "-" + m.group(0).lower(), token)


def read_palette():
    """The `HEX` table of palette.ts as {"boberopia-<kebab>": "#RRGGBB"}."""
    source = PALETTE_TS.read_text()
    block = re.search(r"const HEX = \{(.*?)\} as const;", source, re.S)
    assert block, "HEX table not found in palette.ts"
    pairs = re.findall(r"^\s*(\w+): '(#[0-9A-Fa-f]{6})',", block.group(1), re.M)
    assert pairs, "no colours parsed from palette.ts"
    # Every token line must parse; a value not written as '#RRGGBB' must not vanish silently.
    token_lines = re.findall(r"^\s*\w+:", block.group(1), re.M)
    assert len(token_lines) == len(pairs), "a HEX token in palette.ts is not a '#RRGGBB' literal"
    return {f"boberopia-{kebab(token)}": hex_ for token, hex_ in pairs}


def theme_palette():
    return {k: v for k, v in T.items() if k.startswith("boberopia-")}


def luminance(hex_):
    def channel(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_single_theme_named_boberopia():
    assert list(THEME) == ["Boberopia"]


def test_only_light_mode():
    assert list(T["modes"]) == ["light"]


@pytest.mark.skipif(not PALETTE_TS.exists(), reason="boberopia-cards is not checked out next to this repo")
def test_palette_mirrors_cards():
    assert theme_palette() == read_palette()


def test_palette_is_hex():
    palette = theme_palette()
    assert len(palette) >= 20
    for key, value in palette.items():
        assert re.fullmatch(r"#[0-9A-F]{6}", value), key


def test_frontend_variables_live_in_light_mode():
    # Only the palette sits at the top level; HA variables go in the light mode.
    assert set(T) - set(theme_palette()) == {"modes"}
    assert not any(k.startswith("boberopia-") for k in LIGHT)


def test_brick_card():
    assert LIGHT["ha-card-box-shadow"] == "0 7px 0 #5A4636"
    assert LIGHT["ha-card-border-radius"] == "12px"
    assert LIGHT["ha-card-border-width"] == "3px"
    assert LIGHT["ha-card-border-color"] == "#5A4636"
    assert LIGHT["card-background-color"] == LIGHT["ha-card-background"] == "#FFF8EC"


def test_page_and_studs():
    assert LIGHT["primary-background-color"] == "#C6E8C4"
    assert LIGHT["lovelace-background"] == (
        "radial-gradient(circle at 14px 14px, rgba(255,255,255,0.5) 5px, transparent 6px)"
        " 0 0 / 28px 28px, #C6E8C4"
    )


def test_text_and_accents():
    assert LIGHT["primary-text-color"] == "#4A3828"
    assert LIGHT["secondary-text-color"] == "#7A6452"
    assert LIGHT["ha-color-text-secondary"] == "#7A6452"
    # The palette keeps the cards' muted brown; only the HA text variables darken.
    assert T["boberopia-muted"] == "#8A7462"
    assert LIGHT["primary-color"] == "#0B7A70"
    assert LIGHT["accent-color"] == "#F08A4B"


def test_header_and_sidebar():
    assert LIGHT["app-header-background-color"] == "#8FBF68"
    assert LIGHT["app-header-text-color"] == "#4A3828"
    assert LIGHT["sidebar-background-color"] == "#FFF8EC"


def test_state_colors_from_palette():
    palette = set(theme_palette().values())
    for key in (
        "state-on-color",
        "state-off-color",
        "state-unavailable-color",
        "state-cover-open-color",
        "state-cover-closed-color",
    ):
        assert LIGHT[key] in palette, key


@pytest.mark.parametrize("key", FONT_KEYS)
def test_fonts_start_with_fredoka(key):
    assert LIGHT[key].startswith("'Fredoka'")
    assert LIGHT[key].endswith("sans-serif")


def test_no_card_mod():
    assert not any(k.startswith("card-mod") for k in T)
    assert not any(k.startswith("card-mod") for k in LIGHT)


def test_primary_ramp_is_teal():
    ramp = [f"ha-color-primary-{n}" for n in ("05", "10", "20", "30", "40", "50", "60", "70", "80", "90", "95")]
    lums = []
    for key in ramp:
        value = LIGHT[key]
        assert re.fullmatch(r"#[0-9A-F]{6}", value), key
        r, g, b = (int(value[i:i + 2], 16) for i in (1, 3, 5))
        assert r < g and r < b, f"{key} is not teal"
        lums.append(luminance(value))
    assert lums == sorted(lums), "ramp must get lighter from 05 to 95"
    assert LIGHT["ha-color-primary-40"] == LIGHT["primary-color"]


def test_body_text_contrast():
    # Ink body text must reach WCAG AA (4.5:1) on every surface it sits on.
    ink = LIGHT["primary-text-color"]
    for surface in ("#FFF8EC", "#C6E8C4", "#8FBF68", LIGHT["secondary-background-color"]):
        assert contrast(ink, surface) >= 4.5, surface
    # Secondary text must reach AA on the cream card too.
    assert contrast(LIGHT["secondary-text-color"], "#FFF8EC") >= 4.5
    # Text on the primary colour (buttons) and links on cards.
    assert contrast(LIGHT["text-primary-color"], LIGHT["primary-color"]) >= 4.5
    assert contrast(LIGHT["primary-color"], "#FFF8EC") >= 4.5


def test_rgb_variables_match_hex():
    for name in ("primary-color", "accent-color", "primary-text-color", "secondary-text-color", "card-background-color"):
        hex_ = LIGHT[name]
        rgb = ", ".join(str(int(hex_[i:i + 2], 16)) for i in (1, 3, 5))
        assert LIGHT[f"rgb-{name}"] == rgb, name


def test_referenced_palette_vars_are_defined():
    for name in set(re.findall(r"var\(--(boberopia-[\w-]+)", THEME_PATH.read_text())):
        assert name in T, f"--{name} referenced but not defined"


def test_no_private_or_borrowed_words():
    # Personal words stay out of the repo: set BOBEROPIA_FORBIDDEN_WORDS="word1,word2" locally.
    extra = [w.strip().lower() for w in os.environ.get("BOBEROPIA_FORBIDDEN_WORDS", "").split(",")]
    words = ("hk_", "button_card_templates", "homelab", "inspired by", *[w for w in extra if w])
    for p in ROOT.rglob("*"):
        if p.is_file() and not SKIP_DIRS.intersection(p.parts) and p.name != "test_theme.py":
            text = p.read_text(errors="ignore").lower()
            for word in words:
                assert word not in text, f"{word} in {p}"


def test_hacs_json():
    with (ROOT / "hacs.json").open() as f:
        h = json.load(f)
    assert h == {"name": "Boberopia", "render_readme": True, "homeassistant": "2025.5.0"}


TERMINAL_KEYS = json.loads((ROOT / "tests/fixtures/terminal-theme-keys.json").read_text())
# Terminal keys this theme leaves out, each with the reason.
TERMINAL_EXCLUDED = {
    "card-mod-card": "terminal-only decoration",
    "card-mod-sidebar": "terminal-only decoration",
    "card-mod-theme": "terminal-only decoration",
    **{
        name: "terminal palette variable, not a Home Assistant key; Boberopia exposes its own --boberopia-* palette"
        for name in (
            "bober-amber",
            "bober-bright",
            "bober-cyan",
            "bober-dim",
            "bober-font",
            "bober-green",
            "bober-red",
            "bober-text",
        )
    },
}


def test_covers_terminal_variables():
    missing = [k for k in TERMINAL_KEYS if k not in LIGHT and k not in TERMINAL_EXCLUDED]
    assert not missing, f"terminal variables not themed: {missing}"
    assert all(k in TERMINAL_KEYS for k in TERMINAL_EXCLUDED), "stale exclusion"


def test_rgb_keys_match_their_hex():
    for key, value in LIGHT.items():
        base = LIGHT.get(key[4:]) if key.startswith("rgb-") else None
        if base and base.startswith("#"):
            assert value == ", ".join(str(int(base[i:i + 2], 16)) for i in (1, 3, 5)), key


@pytest.mark.parametrize(
    ("fg", "bg"),
    [
        ("mdc-dialog-content-ink-color", "ha-dialog-surface-background"),
        ("input-ink-color", "input-fill-color"),
        ("sidebar-selected-text-color", "sidebar-background-color"),
    ],
)
def test_surface_text_contrast(fg, bg):
    assert contrast(LIGHT[fg], LIGHT[bg]) >= 4.5, (fg, bg)


def test_code_syntax_contrast():
    for key in (k for k in LIGHT if k.startswith("codemirror-")):
        assert contrast(LIGHT[key], LIGHT["code-editor-background-color"]) >= 3, key
