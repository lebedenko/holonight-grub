#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Generate all runtime assets without changing source references."""
import argparse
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
    if local_dir is not None and local_dir.exists():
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

def generate_static_text(out):
    """Supersample fixed text with explicit bundled fonts and baseline positions."""
    run('magick', '-size', '468x120', 'xc:none',
        '-font', ROOT / 'assets/fonts/InterVariable.ttf', '-pointsize', '44',
        '-kerning', '10', '-fill', '#7192ba', '-annotate', '+0+76', 'AUTO BOOT IN',
        '-resize', '117x30', f'PNG32:{out / "auto-boot.png"}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=pathlib.Path)
    parser.add_argument('--bundled-only', action='store_true', help='ignore local icon overrides')
    options = parser.parse_args()
    out = options.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    work = out.parent / 'artwork'
    work.mkdir(exist_ok=True)
    mkfont = shutil.which('grub-mkfont') or shutil.which('grub2-mkfont') or 'grub-mkfont'
    for tool in ('inkscape', 'magick', mkfont):
        if not shutil.which(tool):
            sys.exit(f'Missing build dependency: {tool}')
    shutil.copy2(ROOT / 'theme/theme.txt', out / 'theme.txt')
    wallpaper = ROOT / 'assets/wallpaper.png'
    run('inkscape', ROOT / 'assets/artwork/overlay.svg', '-w', '3840', '-h', '2160', '-o', work / 'overlay.png')
    run('magick', wallpaper, work / 'overlay.png', '-compose', 'over', '-composite', f'PNG24:{out / "wallpaper.png"}')
    labels = (
        ('BOOT MANAGER', 226, 180, 14, 7),
        ('SIMPLE', 140, 326, 14, 8),
        ('BEAUTIFUL', 140, 355, 14, 8),
        ('YOURS', 140, 383, 14, 8),
        ('Navigate', 168, 851, 14, 1.5),
        ('Boot', 322, 851, 14, 1.5),
        ('Edit entry', 441, 851, 14, 1.5),
        ('Command line', 602, 851, 14, 1.5),
    )
    scale = 3840 / 1672
    args = ['-font', ROOT / 'assets/fonts/InterVariable.ttf', '-fill', '#7192ba']
    for label, x, y, size, tracking in labels:
        args += ['-pointsize', str(size * scale), '-kerning', str(tracking * scale),
                 '-annotate', f'+{round(x * scale)}+{round(y * scale)}', label]
    run('magick', out / 'wallpaper.png', *args, f'PNG24:{out / "wallpaper.png"}')
    generate_static_text(out)
    for name in ('branding.png', 'hints.png'):
        (out / name).unlink(missing_ok=True)
    (out / 'logo.png').unlink(missing_ok=True)
    (out / 'rajdhani-40.pf2').unlink(missing_ok=True)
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
    for name in ('center', 'tick'):
        run('inkscape', ROOT / f'assets/artwork/{name}.svg', '-o', out / f'{name}.png')
    local_icons = None if options.bundled_only else ROOT / 'assets/icons.local'
    generate_icons(ROOT / 'assets/artwork/icons', local_icons, out / 'icons')
    notices = out / 'licenses'
    notices.mkdir(exist_ok=True)
    for source in (ROOT / 'assets/artwork/icons/Tux-NOTICE.md', ROOT / 'LICENSES/CC0-1.0.txt'):
        shutil.copy2(source, notices / source.name)
    # Suppress timestamps and palette optimization in generated runtime assets.
    for png in out.rglob('*.png'):
        run('magick', png, '-strip', '-define', 'png:exclude-chunks=date,time', f'PNG32:{png}')
    for family, filename, sizes in (
        ('Inter', 'InterVariable.ttf', (20, 24)),
    ):
        for size in sizes:
            run(mkfont, '-n', family, '-s', size, '-o', out / f'{family.lower()}-{size}.pf2', ROOT / 'assets/fonts' / filename)

if __name__ == '__main__':
    main()
