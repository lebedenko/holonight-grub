<!--
SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
SPDX-License-Identifier: GPL-3.0-or-later
-->

# Agent instructions

Before changing fixed boot styling within existing offline and deployment constraints, read the umbrella theme usage rules
([coordinated checkout](../docs/design/theme-usage.md) · [standalone](https://github.com/lebedenko/holonight/blob/main/docs/design/theme-usage.md)).

## Communication and work style

- Communicate in English, including plans, status updates, summaries, and final answers. Use Russian or Ukrainian only when explicitly requested in the current message.
- Inspect the repository and existing conventions before editing. Prefer small, reviewable changes and simple, maintainable code.
- Preserve existing style. Do not introduce frameworks, dependencies, large abstractions, or unrelated refactoring without clear justification.
- Explain architectural trade-offs when relevant.
- Before finishing, summarize changed files and verification performed. If a check cannot run, explain exactly why.

## Project layout

This repository builds a standalone HoloNight GRUB theme and a disposable QEMU preview. CMake orchestrates Python scripts; there is no compiled application or host installation target.

- `theme/theme.txt`: native GRUB theme properties and layout.
- `assets/artwork/`: editable SVG artwork and class icons.
- `assets/references/mockup.png` and `assets/wallpaper.png`: supplied source images; preserve unchanged.
- `assets/fonts/`: bundled fonts and their original license notices.
- `scripts/build.py`: generates PNG slices, wallpaper, icons, and PF2 fonts.
- `scripts/preview.py`: builds synthetic rescue media and runs isolated QEMU previews.
- `tests/check.py`: validates generated assets and rescue configuration contracts.
- `docs/DESIGN.md`, `docs/VERIFICATION.md`, and `ASSET_PROVENANCE.md`: design, verification history, and asset origins. Consult current provenance rather than repeating older unresolved licensing statements.
- `build/`: generated assets, temporary artwork, and local preview evidence. Edit sources rather than generated output.

## Implementation constraints

- Keep menu entries dynamic and native to GRUB. Do not bake OS names, entry counts, partition details, or GRUB versions into artwork.
- Preserve complete nine-slice sets, relative resource paths, expected PF2 font names, and 8-bit RGB/RGBA PNG output. Avoid indexed PNGs.
- Preserve GRUB's reserved `__timeout__` ID for both countdown components and the explicit `%d` label template.
- Keep builds independent of network access and host font selection by using bundled fonts.
- Keep previews isolated: synthetic entries, no host disks, disabled networking, private writable firmware variables, and temporary rescue media.
- Do not modify host bootloader files, firmware settings, or neighboring repositories as part of routine development.
- Match existing Python, SVG, GRUB, and CMake conventions. Preserve SPDX metadata, third-party notices, and asset provenance when adding or changing files.

## Verification

Start with the narrowest relevant check, then run broader checks when the change warrants them:

- `task build`: configure CMake and generate runtime assets under `build/theme/`.
- `ctest --test-dir build --output-on-failure`: validate already-built assets and generated GRUB configuration syntax.
- `task test`: build and run the asset checks.
- `task reuse`: validate licensing metadata; requires the separately installed REUSE tool.
- `task preview`: interactive UEFI preview at 1920×1080.
- `task preview -- --resolution 2560x1440 --capture --timeout 25`: headless screenshots and navigation evidence.
- `task preview -- --firmware bios --resolution 1920x1080 --capture --timeout 25`: BIOS capture.

For visual changes, inspect actual QEMU captures; static checks alone do not establish rendering correctness. Cover UEFI at 1280×720, 1920×1080, and 2560×1440 plus BIOS smoke testing when layout or rendering changes warrant it. Check selection, submenu return, scrolling, long-title clipping, missing icons, and countdown cancellation/expiry. Verify captured dimensions because firmware can fall back to another graphics mode. Evidence is saved under `build/evidence/`; repeated runs replace evidence for the same configuration.

Build and preview tools are listed in `docs/DEVELOPMENT.md`. Do not claim physical-machine, Secure Boot, or additional toolchain compatibility without testing it.

## Safety

- Never run destructive commands without explicit confirmation or rewrite Git history unless explicitly requested.
- Preserve unrelated user changes.
- Do not touch secrets, credentials, `.env` files, private keys, or generated dependency lockfiles unless required for the task.
