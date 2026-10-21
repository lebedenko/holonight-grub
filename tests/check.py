#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Check asset contracts consumed by the native theme and rescue config."""
from pathlib import Path
import re
import struct
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from preview import config

out = Path(sys.argv[1])
text = (out / 'theme.txt').read_text()
for resource in re.findall(r'"([^"\n]+\.(?:png|pf2))"', text):
    assert not resource.startswith('/'), resource
    matches = list(out.glob(resource))
    assert matches, f'Missing theme resource {resource}'
    if '*' in resource:
        assert len(matches) == 9, f'Incomplete nine-slice: {resource}'
for png in out.rglob('*.png'):
    data = png.read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n', png
    assert all(struct.unpack('>II', data[16:24])), png
    assert data[24] == 8 and data[25] in (2, 6), f'GRUB needs 8-bit RGB/RGBA PNG: {png}'
for name in ('linux', 'windows', 'firmware', 'arch', 'archlinux', 'gnu-linux', 'efi'):
    assert (out / 'icons' / f'{name}.png').is_file(), name
for icon in (out / 'icons').glob('*.png'):
    assert struct.unpack('>II', icon.read_bytes()[16:24]) == (32, 32), icon
for notice in ('Tux-NOTICE.md', 'CC0-1.0.txt'):
    assert (out / 'licenses' / notice).is_file(), notice
for font in ('Inter Regular 20', 'Inter Regular 24'):
    assert any(font.encode() in p.read_bytes() for p in out.glob('*.pf2')), f'Missing loaded font {font}'
for resolution in ('1280x720', '1920x1080', '2560x1440'):
    cfg = config(resolution, 15)
    assert 'set gfxterm_font="Inter Regular 20"' in cfg
    subprocess.run(['grub-script-check'], input=cfg, text=True, check=True)
    for font in re.findall(r'loadfont /boot/grub/themes/holonight/(.*)', cfg):
        assert (out / font).exists()
assert text.count('id = "__timeout__"') == 3
assert {p.name for p in out.glob('*.pf2')} == {'inter-20.pf2', 'inter-24.pf2'}
for name, dimensions in (('branding.png', (280, 138)), ('hints.png', (800, 26)),
                         ('auto-boot.png', (144, 30))):
    data = (out / name).read_bytes()
    assert struct.unpack('>II', data[16:24]) == dimensions, name
    assert data[25] == 6, f'Static text needs transparency: {name}'
assert 'text = "%d s"' in text
assert 'num_ticks = 0' in text and 'center_bitmap = "auto-boot.png"' in text
assert not re.search(r'text = "(?!%d s)[^"\n]+"', text)
print('Resource paths, static text, PNGs, nine-slices, PF2 names and GRUB configurations passed.')
