#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Package built runtime assets without preview or build intermediates."""
import argparse
import os
from pathlib import Path
import shutil
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def package(theme, output):
    if not (theme / 'theme.txt').is_file():
        raise ValueError('Build the theme before packaging')
    output = output.resolve()
    with tempfile.TemporaryDirectory(dir=output.parent, prefix='.holonight-package-') as tmp:
        stage = Path(tmp)
        shutil.copytree(theme, stage / 'theme')
        for source in (ROOT / 'LICENSES/GPL-3.0-or-later.txt',
                       ROOT / 'LICENSES/OFL-1.1.txt',
                       ROOT / 'assets/fonts/Inter-OFL.txt',
                       ROOT / 'assets/fonts/Rajdhani-OFL.txt'):
            (stage / 'theme/licenses').mkdir(exist_ok=True)
            shutil.copy2(source, stage / 'theme/licenses' / source.name)
        shutil.copy2(ROOT / 'scripts/install.sh', stage / 'install.sh')
        (stage / 'install.sh').chmod(0o755)
        archive = stage / 'package.tar.gz'
        with tarfile.open(archive, 'w:gz') as tar:
            tar.add(stage / 'theme', arcname='theme')
            tar.add(stage / 'install.sh', arcname='install.sh')
        os.replace(archive, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('theme', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    package(args.theme, args.output)
