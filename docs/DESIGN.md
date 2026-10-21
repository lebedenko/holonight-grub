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

The cards use 48-pixel horizontal and 16-pixel vertical slices, preserving their
small chamfers while straight edges and centers stretch. Both card sources are
128×88 with a 56-pixel middle band matching the native item height. Dark
translucent fills, thin muted-blue outlines, thicker left accents and right
chevrons follow the reference; selection uses cyan accents and a subtle blue
fill without changing geometry. Chevrons stay inside the fixed right border,
outside the title area. Placement is proportional;
fonts and icons remain fixed for readability. GRUB handles scrolling, clipping,
selection and submenu navigation. Class icons are optional: unknown classes leave
an empty icon slot. Unlike the mockup, native entries have no subtitle. Two
components share GRUB's reserved `__timeout__` ID: a live text label and a circular
indicator. GRUB hides them both when keyboard input cancels the countdown.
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

Host installation/uninstallation and umbrella integration are intentionally
outside this milestone. Asset licensing and owner authorization are recorded in `ASSET_PROVENANCE.md`.
