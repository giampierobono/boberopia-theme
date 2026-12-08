# Boberopia

A cozy, light Home Assistant theme: a mint page dotted with white studs, cream
cards with a warm brown outline and a solid brick shadow, a leaf-green header,
a cream sidebar and rounded type. Set app-wide, it restyles the whole frontend
(dashboards, dialogs, settings pages, forms); set per view, it styles that
view's content. It needs no card-mod, and it exposes its palette as
`--boberopia-*` CSS variables.

[![HACS: custom repository](https://img.shields.io/badge/HACS-custom%20repository-41BDF5)](#hacs-as-a-custom-repository)
[![Release](https://img.shields.io/github/v/release/giampierobono/boberopia-theme?color=7FC77F)](https://github.com/giampierobono/boberopia-theme/releases/latest)
[![Validate](https://github.com/giampierobono/boberopia-theme/actions/workflows/validate.yml/badge.svg)](https://github.com/giampierobono/boberopia-theme/actions/workflows/validate.yml)
[![Home Assistant 2025.5+](https://img.shields.io/badge/Home%20Assistant-2025.5%2B-18BCF2)](https://www.home-assistant.io/)
[![License: MIT](https://img.shields.io/badge/license-MIT-7FC77F)](LICENSE)

## Screenshots

![Boberopia on the Home Assistant overview dashboard: the mint studded page, cream brick cards for the areas and summaries, the leaf-green header and the cream sidebar](docs/images/dashboard.png)

![Boberopia on the Home information settings page: cream cards with brick shadows, soft cream fields and a mint highlight on the chosen option](docs/images/settings.png)

![Boberopia on a phone: the overview dashboard with summaries in two columns and the area cards below](docs/images/mobile.png)

All screenshots come from a throwaway demo instance, with the stock Home
Assistant cards and without card-mod installed: the theme needs nothing else.
With [Boberopia Cards](https://github.com/giampierobono/boberopia-cards) the
creatures move in too.

## What it sets

- **Page:** mint `#C6E8C4` with a white stud pattern (`lovelace-background`).
- **Cards:** cream `#FFF8EC`, a 3px `#5A4636` outline, a 12px radius and a
  solid `0 7px 0 #5A4636` shadow below, on every standard and third-party card
  that uses `ha-card`.
- **Text:** ink `#4A3828`, with a warm brown `#7A6452` for secondary text
  (a shade darker than the palette's muted `#8A7462`, for readability).
- **Accents:** teal `#0B7A70` for links, buttons, switches, sliders and the
  focus ring (with a full teal `ha-color-primary-*` ramp), and peach-orange
  `#F08A4B` as the accent.
- **Header and sidebar:** a leaf-green `#8FBF68` header with ink text, and a
  cream sidebar with a teal selection.
- **States:** butter-yellow when on, soft brown when off, faded beige when
  unavailable; covers are leaf green when open and wood when closed.
- **Font:** `'Fredoka', 'Nunito', 'Segoe UI Rounded', system-ui, sans-serif`.
  The theme only names the font. Boberopia Cards registers Fredoka on the
  page; without the cards, the rounded fallbacks show.
- **Forms, dialogs, tables:** warm cream surfaces and brown borders instead of
  Home Assistant's greys and blues.

## Installation

Requires Home Assistant 2025.5 or later.

### Prerequisite

HACS only copies the file into `<config>/themes/boberopia/`. The theme appears only if `configuration.yaml` loads themes:

```yaml
frontend:
  themes: !include_dir_merge_named themes
```

After installing, reload themes (the `frontend.reload_themes` action) or
restart Home Assistant.

### HACS, as a custom repository

The theme is not in the HACS store yet, so add it as a custom repository.

1. In HACS, open the menu and choose **Custom repositories**.
2. Add `https://github.com/giampierobono/boberopia-theme` with category **Theme**.
3. Install **Boberopia** and restart Home Assistant (or reload themes).

Once the theme is accepted into the HACS default store, you can skip step 2 and
find it by searching for "Boberopia".

### Manual

1. Copy `themes/boberopia.yaml` into `<config>/themes/`.
2. Make sure `configuration.yaml` loads themes, as above.
3. Run **Developer tools > Actions > frontend.reload_themes**.

## Usage

Pick whichever way suits you; the theme never switches itself on.

- **Per device:** Profile > Theme > **Boberopia**. This is the reliable way:
  the theme then stays light whatever the device prefers.
- **Per view:**

  ```yaml
  views:
    - title: Garden
      theme: Boberopia
  ```

  A per-view theme looks right only when the device is in light mode or
  Boberopia is also your profile theme; on a device in dark mode with another
  profile theme, Home Assistant's dark variables can show through.

- **For everyone, if you wish:** the `frontend.set_theme` action with
  `name: Boberopia` is yours to call, from an automation or Developer tools.

## Light only

Boberopia has one cozy look and no dark mode. When Boberopia is your profile
theme, it always stays light, even if the device is set to dark. Set only per
view with `theme: Boberopia`, it looks right just when the device is in light
mode or Boberopia is also the profile theme.

## Optional extras with card-mod

None needed. Boberopia draws its brick cards, stud pattern and colours with
plain theme variables, so it looks complete without
[card-mod](https://github.com/thomasloven/lovelace-card-mod). With card-mod
installed nothing changes, and Boberopia Cards style themselves either way.

## Palette variables

The palette is exposed at the top level of the theme as `--boberopia-*` CSS
variables, so it applies in every mode. The values match the card set's
palette, hex for hex.

| Variable | Value | Used for |
| --- | --- | --- |
| `--boberopia-alert` | `#E8655A` | Energy bars, text and outlines when something needs you; the `r` markup class. |
| `--boberopia-beige` | `#E6D8C3` | Bricks of things that are off or unavailable, empty bars. |
| `--boberopia-butter` | `#FFE08A` | Bricks and pills of things that are on. |
| `--boberopia-card` | `#FFF8EC` | The card surface. |
| `--boberopia-cheek` | `#FF9FA8` | The creatures' blush. |
| `--boberopia-cream` | `#FFF8EC` | Button fill. |
| `--boberopia-fine` | `#7FC77F` | Energy bars when all is fine. |
| `--boberopia-heat-ink` | `#C25E22` | Warm text and icons that read on cream; the `a` markup class. |
| `--boberopia-ink` | `#4A3828` | Main text. |
| `--boberopia-leaf` | `#C8E6A0` | Garden decoration: leaves. |
| `--boberopia-leaf-dark` | `#B5DC8A` | Garden decoration: darker leaves. |
| `--boberopia-leaf-ink` | `#3F8A3D` | Green text and icons that read on cream; the `g` markup class. |
| `--boberopia-mint` | `#BDE7C8` | Button fill, the tolerance band, the vacuum dock. |
| `--boberopia-muted` | `#8A7462` | Labels, secondary text, the `d` markup class; the theme uses a slightly darker brown for its own secondary text. |
| `--boberopia-outline` | `#5A4636` | The card outline and its solid brick shadow, and the creatures' outline. |
| `--boberopia-page` | `#C6E8C4` | The mint page behind the cards; the theme paints it, with its white studs. |
| `--boberopia-peach` | `#FFCBA8` | Button fill, and rows at fault. |
| `--boberopia-petal` | `#FFB7C5` | Garden decoration: petals. |
| `--boberopia-sky` | `#A9DCF5` | Garden decoration: sky. |
| `--boberopia-sky-dark` | `#2F7FB5` | Blue text and icons that read on cream; the `c` markup class. |
| `--boberopia-sky-light` | `#E4F6FD` | Garden decoration: pale sky. |
| `--boberopia-watch` | `#F2C94C` | Energy bars when something deserves an eye. |
| `--boberopia-wood` | `#C8956A` | Garden decoration: window wood. |

## Pairs with Boberopia Cards

[Boberopia Cards](https://github.com/giampierobono/boberopia-cards) is the
companion card set, with original creatures living on the cards. The cards read
the variables above with the same values as fallbacks, so they look the same
without the theme, and the theme looks right without the cards (the rounded
fallback fonts show instead of Fredoka). Together, the theme brings the rest of
the frontend along.

## Development

Small fixes and kind suggestions are welcome as issues or pull requests.

```sh
python3 -m venv .venv && .venv/bin/pip install pytest pyyaml yamllint
git config core.hooksPath .githooks
.venv/bin/yamllint . && .venv/bin/python -m pytest -q
```

The theme palette is checked against `tests/fixtures/cards-palette.json`, a
snapshot of the cards' `src/shared/palette.ts`. When the cards palette
changes, refresh it with `tools/sync-palette.sh <path-to-boberopia-cards>`.
The test that compares the snapshot with a `boberopia-cards` checkout next to
this repo is skipped when there is none. Keep private words out of the repo by
listing them in `BOBEROPIA_FORBIDDEN_WORDS="word1,word2"` when running the
tests. `tests/fixtures/terminal-theme-keys.json` lists the keys of
[bober-terminal-theme](https://github.com/giampierobono/bober-terminal-theme),
the sibling theme the coverage test compares against, so Boberopia styles at
least everything it styles: regenerate the file from that theme's top-level
keys plus its `modes.dark` keys, sorted.

`tools/deploy-dev.sh` copies the theme to a Home Assistant for a quick look
and reloads the themes. Set `BOBEROPIA_THEME_TARGET` (an absolute folder named
`boberopia`, such as `<ha_config>/themes/boberopia`; only that folder is
created, so its parent must already exist), `HA_URL` and `HA_TOKEN` (a
long-lived admin token). It prints only the HTTP status. Shell scripts are
checked with `shellcheck`.

## License

MIT
