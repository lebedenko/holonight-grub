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

## Menu-item frames (2026-10-21)

- Updated normal/selected artwork together: small fixed-corner chamfers,
  translucent fills, thin outlines, thicker left accents and centered right
  chevrons. The selected state uses cyan accents with identical geometry.
  Sources are 128×88; slices retain 24×16 corners and a 56-pixel middle band.
  Menu placement, item dimensions, spacing, fonts and icons are unchanged.
- `task test` passed both CTest suites; `task reuse` passed after an approved
  rerun allowing its local multiprocessing socket. `git diff --check` passed.
- Fresh QEMU captures passed at UEFI 1280×720, 1920×1080 and 2560×1440 plus
  BIOS 1920×1080. All seven captures per mode match the requested dimensions.
  Inspected clean slice joins, consistent chamfers, centered chevrons, readable
  selection and long-title clipping before the chevron. Scrolling, submenu
  return, unmatched icons, countdown cancellation and synthetic expiry passed.
- Evidence is local under `build/evidence/`, including
  `<firmware>-<resolution>-frames.png` contact sheets. QEMU required approved
  execution outside the sandbox to bind its private local QMP socket.

## Card padding and accent joins (2026-10-21)

- Both 128×88 frame sources now have continuous left accents following both
  chamfers, with the thin outline drawn last over the accent. Colors and
  transparency are preserved. Horizontal slices are 48/32/48; vertical slices
  remain 16/56/16. Icons are inset 48 pixels and chevron tips sit 32 pixels
  inside the right edge; card placement, dimensions, vertical spacing, fonts
  and icon sizes are unchanged.
- `task test` passed both suites; `task reuse` and `git diff --check` passed.
  REUSE and QEMU needed approved execution outside the sandbox for local sockets.
- Fresh UEFI captures at 1280×720, 1920×1080 and 2560×1440 and BIOS captures at
  1920×1080 match all requested framebuffer dimensions. Full-size menu crops
  show clean left corners and slice joins in both states, increased icon insets
  and long titles clipped before the chevron. Selection, submenu return,
  scrolling, unmatched icons, countdown cancellation and synthetic expiry passed.
- Local evidence: `build/evidence/padding-contact-sheet.png`,
  `build/evidence/<firmware>-<resolution>-padding-detail.png`, and seven PPM
  captures per firmware/resolution folder. Supplied reference images are unchanged.

## Countdown arc (2026-10-21)

- Replaced 24 square ticks with 128 overlapping antialiased round cyan ticks
  over a translucent blue track. New editable `center.svg` and `tick.svg` use
  the existing Inkscape pipeline and final 8-bit RGBA conversion. The 36×36
  bounds, position, adjacent label, spacing and timeout contracts are preserved.
  An explicit `start_angle = -90deg` starts clockwise depletion at twelve o’clock.
- `task test` passed both CTest suites after rebuilding. `task reuse` and
  `git diff --check` passed. QEMU and REUSE required approved execution outside
  the sandbox to create their private local sockets.
- Fresh UEFI 1280×720, 1920×1080 and 2560×1440 captures and BIOS 1920×1080
  captures were inspected. All 40 PPM images match requested dimensions.
  A local capture wrapper used a synthetic 35-second timeout and added
  snapshots near full (32–33 seconds remaining), around halfway (20–21)
  and near expiry (7–8). Production timing and preview interfaces are unchanged.
- The arc stays continuous with a transparent interior and faint track; no
  visible gaps, clipping or repaint trails appeared across the sampled states.
  GRUB’s integer tick placement leaves minor pixel stepping at this small size.
  Depletion proceeds clockwise from the top. Keyboard input hides both timeout
  components. Selection, submenu return, long-title clipping, missing icons,
  scrolling and synthetic expiry were also inspected successfully.
- Local evidence: `build/evidence/countdown-phases.png`,
  `build/evidence/countdown-navigation.png`, and per-mode `countdown-detail.png`
  plus `08-near-full.ppm`, `09-halfway.ppm` and `10-near-expiry.ppm`.

## Smooth static text (2026-10-21)

- Branding (unchanged logo, HOLONIGHT and BOOT MANAGER), keyboard hints and
  AUTO BOOT IN now use transparent PNGs rendered at 4× size from explicit bundled
  fonts and downsampled to 8-bit RGBA. Fixed branding offsets match the 1080p
  arrangement. Native PF2 ascent metrics set raster baselines; the live `%d s`
  label begins eight pixels after the 144-pixel prefix. SIMPLE. BEAUTIFUL. is
  removed; only Inter 20/24 PF2 files are generated and loaded.
- `task test` passed both suites; final CTest and `git diff --check` passed.
  `task reuse` passed with approved access to its local multiprocessing socket.
  Asset checks cover the three PNG dimensions/transparency, remaining PF2 fonts,
  native seconds template and three reserved timeout IDs.
- Fresh isolated QEMU captures at UEFI 1280×720, 1920×1080 and 2560×1440 plus
  BIOS 1920×1080 were inspected. All 32 framebuffer dimensions match the requested
  modes. Header/footer fit and fixed sizing, smooth raster text, countdown
  baseline alignment, changing digits, cancellation, selection, submenu return,
  scrolling, missing icons, long-title clipping and synthetic expiry passed.
  The zero-tick native circular progress component displays the prefix center
  bitmap and hides with the live seconds and ring on keyboard cancellation.
- An untracked local wrapper adds `08-digits.ppm` two seconds after the first
  capture. It uses synthetic timeouts of 25 or 35 seconds; production preview
  timing and interfaces are unchanged. QEMU required approved execution to bind
  its private QMP socket. Evidence: per-mode `*-static.png` contact sheets,
  `static-branding-detail.png` and `static-countdown-detail.png` under
  `build/evidence/`, alongside the eight captures per firmware/resolution.


## Packaging and removal (2026-10-21)

- Added `task package`, a standard-library archive writer, and the standalone
  Bash installer. The root archive includes generated runtime files, custom
  icons, GPL/OFL texts, original font notices, and existing Tux/CC0 notices.
- Fourteen isolated Python unittest cases exercise archive contents and executable
  permissions, invocation from another directory, install/reinstall, custom icon
  preservation, complete/repeated removal without adjacent theme resources,
  previous theme disabling, drop-ins, conflicting font/terminal overrides,
  command selection, arguments, root requirements, unsupported layouts,
  ownership/symlink checks, missing resources/nine-slices, copy failures,
  partial configuration writes, and rollback after regeneration failure.
  Test copies rewrite fixed paths and mock GRUB commands; host GRUB commands
  cannot be selected by the fixtures.
- Focused tests, `task package`, `task test` (all three CTest suites), Bash syntax,
  and REUSE validation passed. REUSE required approved execution outside the
  sandbox for its local multiprocessing socket. A separate isolated smoke check
  installed and removed the actual built runtime assets successfully.
- No artwork or layout changed; additional QEMU captures were unnecessary.
  Physical-machine installation/removal, Secure Boot, and nonstandard bootloader
  layouts remain unverified. Transaction rollback handles command failures and
  catchable signals; it cannot guarantee recovery after power loss or SIGKILL.
