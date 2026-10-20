#!/usr/bin/env python3
"""Generate all runtime assets without changing source references."""
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

def run(*args):
    subprocess.run([str(a) for a in args], check=True)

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
        # Fixed corners retain angled edges; only the straight regions stretch.
        xs, ys = ((0, 24), (24, 80), (104, 24)), ((0, 16), (16, 48), (64, 16))
        if name in ('scroll', 'thumb'):
            xs = ys = ((0, 2), (2, 2), (4, 2))
        for row, (y, h) in zip(('n', '', 's'), ys):
            for col, (x, w) in zip(('w', '', 'e'), xs):
                part = row + col or 'c'
                run('magick', work / f'{name}.png', '-crop', f'{w}x{h}+{x}+{y}', '+repage', f'PNG32:{out / f"{name}_{part}.png"}')
    run('magick', '-size', '8x8', 'xc:none', f'PNG32:{out / "center.png"}')
    run('magick', '-size', '3x3', 'xc:#73dcff', f'PNG32:{out / "tick.png"}')
    (out / 'icons').mkdir(exist_ok=True)
    for source in (ROOT / 'assets/artwork/icons').glob('*.svg'):
        run('inkscape', source, '-w', '32', '-h', '32', '-o', out / 'icons' / f'{source.stem}.png')
    for alias, original in {'arch': 'linux', 'archlinux': 'linux', 'gnu-linux': 'linux', 'efi': 'firmware'}.items():
        shutil.copy2(out / 'icons' / f'{original}.png', out / 'icons' / f'{alias}.png')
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
