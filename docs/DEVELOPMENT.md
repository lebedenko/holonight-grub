<!--
SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
SPDX-License-Identifier: GPL-3.0-or-later
-->

# HoloNight GRUB development

Before changing fixed boot styling within existing offline and deployment constraints, read the umbrella theme usage rules
([coordinated checkout](../../docs/design/theme-usage.md) · [standalone](https://github.com/lebedenko/holonight/blob/main/docs/design/theme-usage.md)).

Requirements: Python 3, CMake ≥3.20, Task, Inkscape, ImageMagick 7, GRUB tools
(`grub-mkfont`, `grub-mkrescue`, `grub-script-check`), xorriso, mtools,
QEMU x86 and OVMF. Both GRUB `x86_64-efi` and `i386-pc` modules are needed for
the hybrid ISO. On Arch, the extra ISO tools are `libisoburn` and `mtools`.
Fonts and their licenses are bundled; no network access is needed for builds.

```
task build
task test
task preview
# Alternate firmware or display mode:
task preview -- --firmware bios --resolution 1280x720
# Headless capture and navigation exercise:
task preview -- --resolution 2560x1440 --capture --timeout 25
```

The default is UEFI at 1920×1080. QEMU opens a display for interactive preview;
close it to stop the VM. All entries are synthetic. Use arrows, Enter and Escape
to navigate; E edits an entry and C opens GRUB's console. Host boot files and
firmware settings are never changed by builds, tests, or previews.

`--capture` saves QMP PPM screenshots and logs under
`build/evidence/FIRMWARE-WIDTHxHEIGHT/`, then exits. Convert PPMs with
`magick screenshot.ppm screenshot.png` if needed. The capture script waits fifteen
seconds for firmware startup; use `--timeout 25` or longer for countdown evidence.
On slower hosts, inspect captures for startup screens before treating them as
results. Requested graphics modes can fall back to firmware defaults; verify the
captured image dimensions. Repeat runs replace evidence for that configuration.

To reproduce the README screenshot, capture the 1920×1080 UEFI preview and
convert its first countdown frame:

```sh
task preview -- --firmware uefi --resolution 1920x1080 --capture --timeout 25
magick build/evidence/uefi-1920x1080/01-countdown.ppm docs/screenshots/boot-menu.png
```

OVMF defaults match Arch's `/usr/share/edk2/x64/OVMF_{CODE,VARS}.4m.fd`.
Other distributions can pass `--ovmf-code PATH --ovmf-vars PATH`. Code and vars
must be a matching firmware pair. Every run makes its own writable vars copy.
No KVM permission is required; QEMU can use software emulation.

The original mockup and 4K wallpaper are preserved in `assets/`.
Generated runtime theme: `build/theme/`. Edit source SVGs in `assets/artwork/`
and GRUB properties in `theme/theme.txt`, then rebuild. Keep references unchanged.
See [design](DESIGN.md), [asset provenance](../ASSET_PROVENANCE.md), and the
[GRUB theme reference](https://www.gnu.org/software/grub/manual/grub/html_node/Theme-file-format.html).
Compatibility is limited to verified toolchains; see [verification history](VERIFICATION.md).

Project-owned code, documentation, and artwork are licensed under
[GPL-3.0-or-later](../LICENSE). The bundled Inter and Rajdhani fonts remain under
[OFL-1.1](../LICENSES/OFL-1.1.txt); their original notices are preserved in
[Inter-OFL.txt](../assets/fonts/Inter-OFL.txt) and
[Rajdhani-OFL.txt](../assets/fonts/Rajdhani-OFL.txt).

License validation requires the REUSE tool (`reuse`), available separately from
the build dependencies. Run `task reuse` to check licensing metadata across the
repository; this task runs independently of builds and tests.

## Local OS icons

Linux uses the bundled color Tux; Windows keeps the original “W” badge.
No official distro or Microsoft logos are bundled. To supply your own icons:

1. Create the ignored folder `assets/icons.local/`.
2. Add top-level SVG or PNG files named for GRUB classes, such as `arch.svg`,
   `ubuntu.png`, or `windows.svg`. Use only one file per stem.
3. Run `task build` (or `task test`) and use the rebuilt `build/theme/`.

Icons are centered in transparent 32×32 RGBA PNGs with their aspect ratio
preserved. Unrelated files and subdirectories are ignored; duplicate stems and
invalid supported images fail the build. Source files are never modified.
Local icons override bundled icons and aliases. The existing `arch`, `archlinux`
and `gnu-linux` aliases otherwise use the final `linux` icon; `efi` uses the final
`firmware` icon. Overriding `linux.svg` therefore also updates those Linux aliases.
Removing a local file and rebuilding restores its fallback or removes a custom-only
icon from the generated output.

GRUB selects icons through native menu classes: `--class ubuntu --class gnu-linux`
uses `ubuntu.png` when supplied, otherwise Tux. Without a Windows override,
`--class windows` uses “W”. Entries with no matching class remain iconless.
The theme does not infer OS names from titles or change host GRUB configuration.
You are responsible for redistribution rights to your custom images.

Bundled Tux artwork is third-party CC0 artwork, credited to Larry Ewing (original
Tux made with GIMP), Garrett LeSage and IFo Hancroft. Its original notice and CC0
license are copied into `build/theme/licenses/`; see [provenance](../ASSET_PROVENANCE.md).

## Packaging

Run `task package` to build `holonight-grub.tar.gz` in the repository root.
It contains runtime assets (including local icons), license notices, and an
executable Bash installer. Redistribution rights for custom icons remain your
responsibility. Packaging never changes the host bootloader.

See the [installation guide](../README.md#package-and-install) for supported
layouts and activation commands.

## Installer internals

The installer can run from any working directory. It requires Bash, standard
GNU filesystem utilities, root privileges, and `update-grub` or `grub-mkconfig`.
It installs into `/boot/grub/themes/holonight`, disables active `GRUB_THEME`
assignments in `/etc/default/grub` and `*.cfg` files in `/etc/default/grub.d`,
and adds a marked block selecting the theme, Inter 20, and `gfxterm` output.
Your `GRUB_GFXMODE` resolution is preserved. Conflicting terminal or font
overrides in drop-ins are rejected before changes are committed. Configuration
files are trusted shell code, as they are for GRUB itself; unusual conditional
or multiline theme assignments may require manual adjustment before installation.
See the [GRUB configuration reference](https://www.gnu.org/software/grub/manual/grub/html_node/Simple-configuration.html).

Reinstallation replaces packaged files and preserves additional installed icons.
Packaged files are staged without preserving source ownership; the installed
theme is explicitly owned by root, with directories set to 755 and files to 644.
An ownership marker protects unrelated existing directories; symlink destinations
are refused. Uninstall removes the entire owned directory, including added icons,
and the managed block. Prior theme assignments stay commented; subsequently added
active assignments are also disabled so GRUB regenerates without a theme. Other
themes and unrelated configuration are retained.

Configuration generation uses `update-grub` when available, otherwise
`grub-mkconfig -o /boot/grub/grub.cfg`. No firmware installation command is run.
Temporary backups restore configuration, installed assets, and `grub.cfg` if an
operation fails; if restoration itself fails, the error identifies retained
backups. Successful transactions remove their temporary files. Keep a separate
system backup for recovery from power loss or forced termination.

Installation/removal has been verified with isolated filesystem fixtures and
mocked GRUB commands only. Physical-machine installation, Secure Boot, and other
bootloader layouts remain unverified.
