<!--
SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
SPDX-License-Identifier: GPL-3.0-or-later
-->

# HoloNight GRUB theme and disposable preview

The first milestone styles GRUB's native dynamic menu using the supplied space
wallpaper, angled cards, cyan/violet accents, HoloNight logo and a framed footer.
The mockup is a visual reference, not a background containing baked menu titles.
No OS names, entry counts, partition details or GRUB version appear in the theme.

Runtime consists only of a GRUB theme, PNGs and PF2 fonts. CMake has no compiled
language or install target. Python orchestrates Inkscape rasterization,
ImageMagick slicing/composition and grub-mkfont conversion. The decorative overlay
is composited into the generated wallpaper to avoid a full-screen image component
being repainted on every timeout tick. The supplied source PNG is unchanged. Fonts are vendored to make input
selection independent of the host's font configuration. Identical input and tool
versions give reproducible asset generation; different renderer versions may
produce different bytes.

Fixed text is rasterized with ImageMagick at 4× size and downsampled to 8-bit
RGBA PNGs using explicit bundled font paths. `branding.png` combines the unchanged
logo, Rajdhani 40 HOLONIGHT at (80, 5) and Inter 20 BOOT MANAGER at (0, 108),
anchored at 8%/8% with fixed 280×138 bounds. Baselines preserve the PF2 ascents
(36 pixels for Rajdhani 40 and 23 for Inter 20). `hints.png` keeps the existing
footer wording and position. `auto-boot.png` is 144×30; the live seconds begin
eight pixels after it on the same baseline. Only Inter 20/24 PF2 files are
built and loaded for native menu, seconds and console text. Rajdhani remains
bundled solely for raster branding. The SIMPLE. BEAUTIFUL. label is removed.

The cards use 48-pixel horizontal and 16-pixel vertical slices, preserving their
small chamfers while straight edges and centers stretch. Both card sources are
128×88 with a 56-pixel middle band matching the native item height. Dark
translucent fills, thin muted-blue outlines, thicker left accents and right
chevrons follow the reference; selection uses cyan accents and a subtle blue
fill without changing geometry. Chevrons stay inside the fixed right border,
outside the title area. Placement is proportional;
fonts and icons remain fixed for readability. GRUB handles scrolling, clipping,
selection and submenu navigation. Class icons are optional: unknown classes leave
an empty icon slot. Unlike the mockup, native entries have no subtitle. Three
components share GRUB's reserved `__timeout__` ID: a live `%d s` label, a circular
indicator and the static prefix. GRUB hides all three when keyboard input cancels
the countdown. The prefix uses a second native `circular_progress` with
`num_ticks = 0`, a valid tick bitmap and `auto-boot.png` as its center bitmap;
this gives fixed artwork the same native timeout visibility as the live label.
The 36×36 indicator uses 128 overlapping antialiased cyan round ticks over a
faint translucent blue track with a transparent interior. Depletion starts at
twelve o’clock and erases clockwise. Editable `center.svg` and `tick.svg` render
to 8-bit RGBA bitmaps; the 4×4 tick gives GRUB a 15-pixel placement radius.
Integer pixel placement limits smoothness at this small size.

The icon inset is 48 pixels. The fixed right slice reserves space for the
chevron, whose tip sits 32 pixels inside the card edge, and clips long titles
before it. Both frame states use a continuous left accent following the two
chamfers, with the thin outer outline drawn over the accent for a clean join.
The 128×88 source is sliced horizontally at 48/32/48 and vertically at 16/56/16;
card placement, outer dimensions, vertical spacing, fonts and icon sizes stay unchanged.

The preview creates a private temporary ISO tree and an ISO with grub-mkrescue.
It attaches only that ISO and, under UEFI, read-only firmware code plus a private
writable variables copy. It attaches no host disks and disables networking.
The synthetic entries echo messages rather than booting operating systems.
QMP is confined to a temporary Unix socket. Screenshots and configuration/logs
remain in ignored `build/evidence`; temporary media are cleaned after QEMU exits.

Acceptance covers UEFI 1280×720, 1920×1080 and 2560×1440, plus BIOS smoke testing.
Screenshots exercise selection, submenu return, missing icons, title clipping,
scrolling, countdown cancellation and expiry. Static checks cover resource paths,
nine-slices, generated font names and rescue configuration syntax. Screenshots
must also be inspected: passing static checks cannot validate theme rendering.

Packaging uses a Python standard-library tar writer, staging runtime output and
license notices before atomically replacing the root archive. CMake's
`package-theme` target depends on the theme; `task package` invokes it.
The standalone Bash installer supports the standard Arch and Debian/Ubuntu GRUB
layout. It stages configuration and assets, checks effective shell settings in
configuration source order, and backs up configuration, assets and generated
`grub.cfg` for rollback. No build or test invokes the installer against host paths.
Fixture tests rewrite fixed system paths in a private script copy rather than
exposing a privileged runtime path override. The installer executes trusted GRUB
configuration as shell code, matching the configuration generator's model.
Umbrella integration remains outside this milestone. Asset licensing and owner
authorization are recorded in `ASSET_PROVENANCE.md`.
