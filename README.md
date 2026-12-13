<!--
SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
SPDX-License-Identifier: GPL-3.0-or-later
-->

# HoloNight GRUB

HoloNight styles the GRUB boot menu.

![HoloNight GRUB menu with a selected entry, OS icons, and a live countdown](docs/screenshots/boot-menu.png)

*HoloNight in QEMU with example boot entries*

## Package and install

Theme activation is supported on Arch and Debian/Ubuntu with an existing
`/boot/grub` installation.

Download `holonight-grub.tar.gz` from the **Assets** section of a
[GitHub release](https://github.com/lebedenko/holonight-grub/releases) when
available. Otherwise, open a successful `main` run in
[GitHub Actions](https://github.com/lebedenko/holonight-grub/actions/workflows/ci.yml?branch=main)
and download `holonight-grub.tar.gz` under **Artifacts**.

From the directory containing the downloaded archive, extract it into a fresh
directory:

```sh
mkdir holonight-grub
cd holonight-grub
tar -xzf ../holonight-grub.tar.gz
```

### Local OS icons

To customize the icons, place transparent 32×32 PNG files in the extracted
`theme/icons/` directory before running the installer. Filenames match GRUB
menu classes. For example, replace `theme/icons/windows.png` to customize the
icon for entries with `--class windows`. Rerun the installer after changing icons.

### Activate the theme

From the extracted directory, run:

```sh
sudo ./install.sh
```

The installer regenerates the GRUB menu. The theme appears on the next boot.

## Uninstall

Keep the extracted installer so you can run this command from the same directory
when you want to remove HoloNight:

```sh
sudo ./install.sh --uninstall
```

Uninstall clears the GRUB theme selection and regenerates the menu.

See the [developer guide](docs/DEVELOPMENT.md) for building, previewing, and packaging.
