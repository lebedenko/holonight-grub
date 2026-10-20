# HoloNight GRUB

A standalone dark GRUB theme with native dynamic menu cards and an isolated QEMU
preview. The original mockup and 4K wallpaper are preserved in `assets/`.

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
firmware settings are never changed. There is no host installation target.

`--capture` saves QMP PPM screenshots and logs under
`build/evidence/FIRMWARE-WIDTHxHEIGHT/`, then exits. Convert PPMs with
`magick screenshot.ppm screenshot.png` if needed. The capture script waits fifteen
seconds for firmware startup; use `--timeout 25` or longer for countdown evidence.
On slower hosts, inspect captures for startup screens before treating them as
results. Requested graphics modes can fall back to firmware defaults; verify the
captured image dimensions. Repeat runs replace evidence for that configuration.

OVMF defaults match Arch's `/usr/share/edk2/x64/OVMF_{CODE,VARS}.4m.fd`.
Other distributions can pass `--ovmf-code PATH --ovmf-vars PATH`. Code and vars
must be a matching firmware pair. Every run makes its own writable vars copy.
No KVM permission is required; QEMU can use software emulation.

Generated runtime theme: `build/theme/`. Edit source SVGs in `assets/artwork/`
and GRUB properties in `theme/theme.txt`, then rebuild. Keep references unchanged.
See [design](docs/DESIGN.md), [asset provenance](ASSET_PROVENANCE.md), and the
[GRUB theme reference](https://www.gnu.org/software/grub/manual/grub/html_node/Theme-file-format.html).
Compatibility is limited to verified toolchains; see `docs/VERIFICATION.md`.
