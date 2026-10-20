<!--
SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
SPDX-License-Identifier: GPL-3.0-or-later
-->

# Local verification

Verified on 2026-10-18/19 using GRUB `2:2.16-1`, QEMU 11.1.2,
OVMF package `202608-1`, Inkscape 1.4.4, ImageMagick 7.1.2-34,
xorriso 1.5.8.pl02 and CMake 4.4.4. This is the tested toolchain, not a claim
about older GRUB or firmware versions. The missing ISO dependencies
`libisoburn` and `mtools` were installed to perform real boots.

Checks performed:

- `task test`: build and CTest passed. Checks cover 8-bit RGB/RGBA PNGs,
  complete nine-slice sets, relative resource paths, expected PF2 font names,
  font loading and `grub-script-check` for all target resolutions.
- Two clean asset builds into separate directories produced byte-identical
  results for all 51 runtime files. PNG timestamps are explicitly excluded.
- Python syntax checks passed. Supplied mockup, wallpaper and copied logo
  were compared byte-for-byte with their source files and remain unchanged.
- QEMU UEFI boots passed at 1280×720, 1920×1080 and 2560×1440; BIOS boot
  passed at 1920×1080. Captured framebuffer dimensions match requested sizes.
- Screenshots were inspected for selection, submenu navigation/return,
  scrolling, long-title clipping, missing icons, countdown cancellation and
  countdown expiry. Expiry executes only the synthetic echo/sleep entry.
  Cards do not overlap; text stays readable at its fixed pixel sizes and
  keyboard hints fit the footer. At 720p, three cards fit at once; scrolling
  exposes the remaining dynamic entries. Long titles are clipped by GRUB.

Evidence remains local and ignored under `build/evidence/`. Each firmware/mode
folder contains `grub.cfg`, ISO/QEMU/serial logs and seven QMP PPM captures:

1. `01-countdown.ppm`: live seconds and circular indicator.
2. `02-canceled.ppm`: keyboard selection and hidden timeout components.
3. `03-submenu.ppm`: native submenu.
4. `04-long-title.ppm`: selected long title.
5. `05-unmatched-icon.ppm`: missing class icon.
6. `06-scrolling.ppm`: last entry and moved scrollbar.
7. `07-expired.ppm`: synthetic entry execution after a fresh countdown.

`build/evidence/contact-sheet.png` shows all 28 captures (rows: UEFI 720p,
1080p, 1440p, then BIOS 1080p; columns follow the list above).

Implementation corrections found through real boots:

- Force RGBA PNG output; ImageMagick's small indexed PNGs were not rendered
  correctly by this GRUB toolchain.
- Use an explicit `%d` timeout label template and GRUB's reserved timeout ID
  for both components.
- Account for nine-slice border heights when spacing native menu items.
- Set `gfxterm_font` explicitly to Inter 20; the branding font selected by
  fallback was too large for GRUB's minimum console dimensions at 720p.
- Load the firmware-native GOP/VBE driver in the preview; loading all video
  drivers produced incomplete redraws during navigation with this toolchain.
- Advertise the requested virtual display resolution through QEMU's EDID.

No physical-machine boot, host installation/uninstallation, Secure Boot or
other toolchain compatibility was tested. Image redistribution licensing and the owner authorization are
recorded in `ASSET_PROVENANCE.md`. This milestone changes no host
bootloader configuration or neighboring repository.

## Tux and local icons (2026-10-21)

- Focused `tests/test_icons.py` passed with real Inkscape/ImageMagick and temporary
  geometric fixtures: SVG/PNG overrides, alias precedence, generic overrides,
  absent local folder, removal/rebuild, ignored files/directories, duplicate stems,
  invalid images, centered aspect preservation, transparency and 32×32 8-bit RGBA.
- `task test` passed both CTest suites. Asset checks now require 32×32 class icons
  and the redistributed Tux notice/CC0 license. `task reuse` passed.
- Fresh QEMU captures at UEFI 1280×720, 1920×1080 and 2560×1440 plus BIOS
  1920×1080 were inspected. Requested framebuffer sizes matched. Tux remains
  readable and Windows retains “W”. Selection, submenu return, scrolling,
  long-title clipping, unmatched icons, countdown cancellation and synthetic
  countdown expiry passed. See `build/evidence/icon-contact-sheet.png`,
  `icon-detail.png` and `icon-expiry-sheet.png`.
- Additional UEFI 1920×1080 evidence under
  `build/local-icon-preview/build/evidence/uefi-1920x1080/` uses a cyan rectangular
  Ubuntu SVG and a yellow portrait Windows PNG. Both render centered with their
  aspect ratios preserved. The first synthetic entry uses
  `--class missing-distro --class gnu-linux` and correctly shows Tux; the submenu
  uses `--class ubuntu --class gnu-linux` and shows the custom SVG.
  Temporary sources were removed and default assets rebuilt afterward.
- The sandbox blocked local QMP and REUSE multiprocessing sockets; these checks
  passed after approved reruns outside that restriction.
