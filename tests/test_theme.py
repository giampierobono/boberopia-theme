import json
import os
import re
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from palette import read_palette  # noqa: E402
# Git internals, planning scratch and git-ignored tooling output.
SKIP_DIRS = {".git", ".superpowers", ".venv", ".pytest_cache", "__pycache__"}
THEME_PATH = ROOT / "themes/boberopia.yaml"
# The cards repo, checked out next to this one, holds the palette source of truth.
PALETTE_TS = ROOT.parent / "boberopia-cards/src/shared/palette.ts"
# Checked-in copy of the cards palette, refreshed with tools/sync-palette.sh.
SNAPSHOT = ROOT / "tests/fixtures/cards-palette.json"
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
def test_snapshot_matches_cards():
    assert json.loads(SNAPSHOT.read_text()) == read_palette(PALETTE_TS)


def test_palette_matches_snapshot():
    assert theme_palette() == json.loads(SNAPSHOT.read_text())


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
        ("input-label-ink-color", "input-fill-color"),
        ("primary-color", "input-fill-color"),
        ("primary-color", "ha-color-form-background"),
    ],
)
def test_surface_text_contrast(fg, bg):
    assert contrast(LIGHT[fg], LIGHT[bg]) >= 4.5, (fg, bg)


def test_secondary_colour_contrast():
    # heat-ink is the best orange that stays warm; neither white nor cream
    # reaches 4.5:1 on it (white 4.27, cream 4.04), so the label text on it
    # (bold button text) is held to 4:1 with white, the better of the two.
    assert LIGHT["mdc-theme-secondary"] == T["boberopia-heat-ink"]
    assert contrast(LIGHT["mdc-theme-on-secondary"], LIGHT["mdc-theme-secondary"]) >= 4
    # Accent text and icons on the cream card.
    assert contrast(LIGHT["mdc-theme-secondary"], LIGHT["card-background-color"]) >= 3


def test_track_contrast():
    cream = LIGHT["card-background-color"]
    assert contrast(LIGHT["slider-track-color"], cream) >= 2
    assert contrast(LIGHT["switch-unchecked-track-color"], cream) >= 3


def test_valve_colour_is_palette():
    assert LIGHT["state-valve-active-color"] == T["boberopia-sky-dark"]


def test_code_syntax_contrast():
    # The bar is 3:1, not 4.5:1: the palette's readable inks are tuned for 3:1
    # on large or accent text, and code is a secondary surface.
    keys = [k for k in LIGHT if k.startswith("codemirror-")]
    assert keys, "no codemirror-* keys to check"
    for key in keys:
        assert contrast(LIGHT[key], LIGHT["code-editor-background-color"]) >= 3, key


def test_readme_lists_every_palette_token():
    readme = (ROOT / "README.md").read_text()
    snapshot = json.loads(SNAPSHOT.read_text())
    missing = [key for key in snapshot if f"`--{key}`" not in readme]
    assert not missing, missing


# Markdown images: ![alt](path) and <img src="path">.
MD_IMAGE = re.compile(r'!\[[^\]]*\]\(([^)\s]+)\)|<img\s[^>]*src="([^"]+)"')


def _markdown_files():
    for path in sorted(ROOT.rglob("*.md")):
        if not SKIP_DIRS.intersection(path.relative_to(ROOT).parts):
            yield path


def test_markdown_images_exist():
    seen = 0
    for md in _markdown_files():
        for match in MD_IMAGE.finditer(md.read_text()):
            target = match.group(1) or match.group(2)
            if re.match(r"^[a-z]+:", target, re.I):
                continue
            path = (md.parent / target).resolve()
            seen += 1
            assert ROOT in path.parents, f"{md.name}: {target} points outside the repo"
            assert path.is_file(), f"{md.name}: {target} does not exist"
    # The README shows the dashboard, settings and phone screenshots.
    assert seen >= 3
