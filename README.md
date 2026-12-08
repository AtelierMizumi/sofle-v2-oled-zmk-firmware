# Sofle V2 wireless: ZMK config with custom OLED screens

ZMK firmware for a wireless Sofle V2 (two nice!nano v2, two SSD1306 128x32 OLEDs).
ZMK is pinned to `v0.3.0`. This repo is also its own ZMK module: it draws both
OLED screens itself.

| Left half | Right half |
| --- | --- |
| Output (USB or Bluetooth profile and link state), battery of both halves, active layer, signature 水海 | One of three animated 1-bit wallpapers, and the battery gauge under it |

| Sakura | Snow | Sea |
| :---: | :---: | :---: |
| ![Sakura: Marisa on her broom](docs/images/sakura.gif) | ![Snow](docs/images/snow.gif) | ![Sea](docs/images/sea.gif) |

- Each wallpaper has 48 frames at 4 fps and shares one wind, so petals, snow,
  waves and Marisa's hair move together.
- To change the wallpaper, go to the ADJUST layer and press the first two keys of
  the right half's top row (back and forward). The choice is saved.
- Space is Ctrl when held: `tap-preferred`, 280 ms tapping term.

## Keymap

Edit it in the [keymap editor](https://nickcoutsos.github.io/keymap-editor), or in
`config/sofle.keymap`.

![Keymap](./keymap-drawer/sofle.svg)

## Flashing

1. Download the `.uf2` files from the [latest release](../../releases/latest),
   or from the `firmware` artifact of a [Build run](../../actions/workflows/build.yml).
2. Double-tap reset on one half. A `NICENANO` drive appears.
3. Copy that half's file to the drive: `sofle_left_nice_nano.uf2` for the left
   half, `sofle_right_nice_nano.uf2` for the right.
4. Repeat for the other half.

If the halves stop pairing with each other, or Bluetooth acts up after a big
update:

1. Flash `settings_reset_nice_nano.uf2` to both halves.
2. Flash the normal firmware again.
3. Pair with the computer again.

## Building

- **CI:** every push builds both halves and runs the OLED tests.
- **Release:** pushing a `v*` tag builds the firmware and attaches it to a GitHub
  release with that name.
- **Local:** `tools/build-local.sh` builds in the same Docker image CI uses.

The design, the art pipeline, the tests and the local build are documented in
[docs/oled-display.md](docs/oled-display.md).
