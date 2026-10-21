<!--
SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
SPDX-License-Identifier: GPL-3.0-or-later
-->

# Asset provenance

- `assets/references/mockup.png` and `assets/wallpaper.png`: supplied by the
  project owner from `~/Documents/HoloNight/grub/`, copied unchanged on
  2026-10-18. Mockup: 1672×940; wallpaper: 3840×2160. The project owner authorized
  licensing both images under GPL-3.0-or-later, attributed to
  2026 Andrii L <lebeden@gmail.com>.
- `assets/artwork/logo.svg`: unchanged copy of `holonight-shell/assets/holonight-logo.svg`.
  That repository's aggregate REUSE metadata attributes Andrii L, 2026, under
  GPL-3.0-or-later (see `LICENSE`).
- Other editable SVG artwork (excluding Tux below) and scripts: created for this project,
  GPL-3.0-or-later. The Windows and firmware class icons are original geometric letter marks,
  not official distribution or Microsoft logos.
- `assets/fonts/InterVariable.ttf`: Inter 4.1, from installed `inter-font 4.1-1`;
  The Inter Project Authors, 2016, SIL OFL 1.1. See
  [the original notice](assets/fonts/Inter-OFL.txt) and
  https://github.com/rsms/inter.
- `assets/fonts/Rajdhani-Regular.otf`: from installed `ttf-rajdhani 2.000-0`;
  Indian Type Foundry, 2014, SIL OFL 1.1. See
  [the original notice](assets/fonts/Rajdhani-OFL.txt) and
  https://github.com/google/fonts/tree/main/ofl/rajdhani.

Generated PNG and PF2 files belong under `build/` and inherit the applicable
source asset licenses. Static branding, hints and timeout-prefix PNGs use the
bundled fonts; branding also includes the unchanged logo. Rajdhani is used only
for rasterization; Inter is also converted to PF2. Font conversion does not
replace the OFL license.

## Tux Linux icon

`assets/artwork/icons/linux.svg` is an unchanged copy of `tux.svg` from
https://github.com/garrett/Tux at revision
`ecd40de64250ea2b24c849e901c3297ad01e54f6`.

SHA-256: `a31038faddfc457ada7948ab18c5cd8bad68863f5520144d5cbed5acb84f7b33`.

Upstream publishes this vector artwork under CC0-1.0 (public domain dedication).
The original Tux illustration was made by Larry Ewing using GIMP; Garrett LeSage
redrew it in Inkscape, and IFo Hancroft refined and cleaned it up. The preserved
[upstream notice](assets/artwork/icons/Tux-NOTICE.md) retains those acknowledgments.
See [CC0](LICENSES/CC0-1.0.txt) and the adjacent REUSE license sidecars.
The [Kernel.org FAQ](https://kernel.org/faq.html) also records credited commercial
reuse of Larry Ewing's Tux. This artwork is distinct from project-owned GPL artwork.
Both the notice and CC0 text are included in generated themes under `licenses/`.
User-supplied local icons retain their own rights and are not licensed by this project.
