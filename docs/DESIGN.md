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

The cards use 24-pixel horizontal and 16-pixel vertical corners, preserving their
angles while straight edges and centers stretch. Placement is proportional;
fonts and icons remain fixed for readability. GRUB handles scrolling, clipping,
selection and submenu navigation. Class icons are optional: unknown classes leave
an empty icon slot. Unlike the mockup, native entries have no subtitle. Two
components share GRUB's reserved `__timeout__` ID: a live text label and a circular
indicator. GRUB hides them both when keyboard input cancels the countdown.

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
