# Boberopia

A cozy, light Home Assistant theme: a mint page dotted with white studs, cream
cards with a warm brown outline and a solid brick shadow, a leaf-green header,
a cream sidebar and rounded type. Set app-wide, it restyles the whole frontend
(dashboards, dialogs, settings pages, forms); set per view, it styles that
view's content. It needs no card-mod.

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
  The theme only names the font. Boberopia Cards registers Fredoka on the page;
  without the cards, the rounded fallbacks show.
- **Forms, dialogs, tables:** warm cream surfaces and brown borders instead of
  Home Assistant's greys and blues.

The theme is light only. It requires Home Assistant 2025.5.0 or newer.

## Installation

HACS support comes later. For now, install it by hand:

1. Copy `themes/boberopia.yaml` into `<config>/themes/`.
2. Make sure `configuration.yaml` loads themes:

   ```yaml
   frontend:
     themes: !include_dir_merge_named themes
   ```

3. Run **Developer tools > Actions > frontend.reload_themes**.

## Usage

- **App-wide, per device:** Profile > Theme > **Boberopia**.
- **App-wide, for everyone:** call the `frontend.set_theme` action with
  `name: Boberopia`.
- **Per view:**

  ```yaml
  views:
    - title: Garden
      theme: Boberopia
  ```

## Palette variables

The palette is exposed at the top level of the theme as `--boberopia-*` CSS
variables, so it applies in every mode.

| Variable | Value | Variable | Value |
| --- | --- | --- | --- |
| `--boberopia-card` | `#FFF8EC` | `--boberopia-fine` | `#7FC77F` |
| `--boberopia-outline` | `#5A4636` | `--boberopia-watch` | `#F2C94C` |
| `--boberopia-ink` | `#4A3828` | `--boberopia-alert` | `#E8655A` |
| `--boberopia-muted` | `#8A7462` | `--boberopia-sky` | `#A9DCF5` |
| `--boberopia-page` | `#C6E8C4` | `--boberopia-sky-light` | `#E4F6FD` |
| `--boberopia-mint` | `#BDE7C8` | `--boberopia-wood` | `#C8956A` |
| `--boberopia-peach` | `#FFCBA8` | `--boberopia-leaf` | `#C8E6A0` |
| `--boberopia-butter` | `#FFE08A` | `--boberopia-leaf-dark` | `#B5DC8A` |
| `--boberopia-beige` | `#E6D8C3` | `--boberopia-cheek` | `#FF9FA8` |
| `--boberopia-cream` | `#FFF8EC` | `--boberopia-petal` | `#FFB7C5` |
| `--boberopia-sky-dark` | `#2F7FB5` | `--boberopia-leaf-ink` | `#3F8A3D` |
| `--boberopia-heat-ink` | `#C25E22` | | |

## Pairs with Boberopia Cards

Boberopia Cards is the companion card set. The cards read these variables
with the same values as fallbacks, so they look the same without the theme;
the theme brings the rest of the frontend along.

## Development

```sh
python3 -m venv .venv && .venv/bin/pip install pytest pyyaml yamllint
git config core.hooksPath .githooks
.venv/bin/yamllint . && .venv/bin/python -m pytest -q
```

The theme palette is checked against `tests/fixtures/cards-palette.json`, a
snapshot of the cards' `src/shared/palette.ts`. When the cards palette
changes, refresh it with `tools/sync-palette.sh <path-to-boberopia-cards>`.
The test that compares the snapshot with a `boberopia-cards` checkout next to
this repo is skipped when there is none. Keep private words out of the repo by listing them in
`BOBEROPIA_FORBIDDEN_WORDS="word1,word2"` when running the tests.

`tools/deploy-dev.sh` copies the theme to a Home Assistant for a quick look
and reloads the themes. Set `BOBEROPIA_THEME_TARGET` (an absolute folder named
`boberopia`, such as `<ha_config>/themes/boberopia`; only that folder is
created, so its parent must already exist), `HA_URL` and `HA_TOKEN` (a
long-lived admin token). It prints only the HTTP status. Shell scripts are
checked with `shellcheck`.

## License

MIT
