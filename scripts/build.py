#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Generate all runtime assets without changing source references."""
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]

def run(*args):
    subprocess.run([str(a) for a in args], check=True)

def generate_icons(source_dir, local_dir, output_dir):
    """Render bundled and optional local class icons; reconcile generated output."""
    sources = {p.stem: p for p in sorted(source_dir.glob('*.svg'))}
    custom = {}
    if local_dir.exists():
        for path in sorted(local_dir.iterdir()):
            if not path.is_file() or path.suffix.lower() not in ('.svg', '.png'):
                continue
            if path.stem in custom:
                raise ValueError(f'Duplicate custom icon stem: {custom[path.stem].name} and {path.name}')
            custom[path.stem] = path
    sources.update(custom)
    aliases = {'arch': 'linux', 'archlinux': 'linux', 'gnu-linux': 'linux', 'efi': 'firmware'}
    output_dir.mkdir(parents=True, exist_ok=True)
    # Stage first so an invalid source does not replace previously usable icons.
    with tempfile.TemporaryDirectory(prefix='holonight-icons-') as tmp:
        stage = pathlib.Path(tmp)
        (stage / 'scratch').mkdir()
        for name, source in sources.items():
            try:
                image = source
                if source.suffix.lower() == '.svg':
                    image = stage / 'scratch/raster.png'
                    image.unlink(missing_ok=True)
                    run('inkscape', source, '--export-area-page', '--export-width=256', '-o', image)
                run('magick', str(image) + '[0]', '-auto-orient', '-resize', '32x32',
                    '-background', 'none', '-gravity', 'center', '-extent', '32x32',
                    '-strip', '-define', 'png:exclude-chunks=date,time', f'PNG32:{stage / (name + ".png")}')
            except subprocess.CalledProcessError as error:
                raise ValueError(f'Invalid icon image: {source}') from error
        for alias, original in aliases.items():
            if alias not in sources:
                shutil.copy2(stage / f'{original}.png', stage / f'{alias}.png')
        expected = {f'{name}.png' for name in sources.keys() | aliases.keys()}
        for stale in output_dir.glob('*.png'):
            if stale.name not in expected:
                stale.unlink()
        for name in expected:
            shutil.copy2(stage / name, output_dir / name)

def main():
    out = pathlib.Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    work = out.parent / 'artwork'
    work.mkdir(exist_ok=True)
    for tool in ('inkscape', 'magick', 'grub-mkfont'):
        if not shutil.which(tool):
            sys.exit(f'Missing build dependency: {tool}')
    shutil.copy2(ROOT / 'theme/theme.txt', out / 'theme.txt')
    wallpaper = ROOT / 'assets/wallpaper.png'
    run('inkscape', ROOT / 'assets/artwork/overlay.svg', '-w', '3840', '-h', '2160', '-o', work / 'overlay.png')
    run('magick', wallpaper, work / 'overlay.png', '-compose', 'over', '-composite', f'PNG24:{out / "wallpaper.png"}')
    run('inkscape', ROOT / 'assets/artwork/logo.svg', '-w', '64', '-h', '64', '-o', out / 'logo.png')
    for name in ('normal', 'selected', 'scroll', 'thumb'):
        run('inkscape', ROOT / f'assets/artwork/{name}.svg', '-o', work / f'{name}.png')
        # Keep chamfers in fixed corners and the chevron in the 56-pixel middle band.
        xs, ys = ((0, 48), (48, 32), (80, 48)), ((0, 16), (16, 56), (72, 16))
        if name in ('scroll', 'thumb'):
            xs = ys = ((0, 2), (2, 2), (4, 2))
        for row, (y, h) in zip(('n', '', 's'), ys):
            for col, (x, w) in zip(('w', '', 'e'), xs):
                part = row + col or 'c'
                run('magick', work / f'{name}.png', '-crop', f'{w}x{h}+{x}+{y}', '+repage', f'PNG32:{out / f"{name}_{part}.png"}')
    run('magick', '-size', '8x8', 'xc:none', f'PNG32:{out / "center.png"}')
    run('magick', '-size', '3x3', 'xc:#73dcff', f'PNG32:{out / "tick.png"}')
    generate_icons(ROOT / 'assets/artwork/icons', ROOT / 'assets/icons.local', out / 'icons')
    notices = out / 'licenses'
    notices.mkdir(exist_ok=True)
    for source in (ROOT / 'assets/artwork/icons/Tux-NOTICE.md', ROOT / 'LICENSES/CC0-1.0.txt'):
        shutil.copy2(source, notices / source.name)
    # Suppress timestamps and palette optimization in generated runtime assets.
    for png in out.rglob('*.png'):
        run('magick', png, '-strip', '-define', 'png:exclude-chunks=date,time', f'PNG32:{png}')
    for family, filename, sizes in (
        ('Inter', 'InterVariable.ttf', (20, 24)),
        ('Rajdhani', 'Rajdhani-Regular.otf', (40,)),
    ):
        for size in sizes:
            run('grub-mkfont', '-n', family, '-s', size, '-o', out / f'{family.lower()}-{size}.pf2', ROOT / 'assets/fonts' / filename)

if __name__ == '__main__':
    main()
