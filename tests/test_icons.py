#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Exercise real rasterizers with project-owned geometric fixtures."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from build import generate_icons


def rectangle(path, color='red'):
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="40"><path fill="{color}" d="M0 0H80V40H0Z"/></svg>')


class IconGeneration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.bundled, self.local, self.out = [self.root / p for p in ('bundled', 'local', 'out')]
        self.bundled.mkdir()
        self.local.mkdir()
        for name in ('linux', 'windows', 'firmware'):
            rectangle(self.bundled / f'{name}.svg')

    def build(self):
        generate_icons(self.bundled, self.local, self.out)

    def pixels(self, name):
        return subprocess.check_output(['magick', str(self.out / f'{name}.png'), '-depth', '8', 'RGBA:-'])

    def test_overrides_aliases_normalization_and_removal(self):
        self.build()
        default_linux = self.pixels('linux')
        default_windows = self.pixels('windows')
        rectangle(self.local / 'linux.svg', 'blue')
        rectangle(self.local / 'arch.svg', 'lime')
        subprocess.run(['magick', '-size', '40x80', 'xc:yellow', str(self.local / 'windows.png')], check=True)
        rectangle(self.local / 'ubuntu.svg', 'cyan')
        (self.local / 'notes.txt').write_text('ignored')
        (self.local / 'nested').mkdir()
        (self.local / 'nested/bad.svg').write_text('ignored')
        self.build()
        self.assertNotEqual(default_linux, self.pixels('linux'))
        self.assertEqual(self.pixels('linux'), self.pixels('gnu-linux'))
        self.assertEqual(self.pixels('linux'), self.pixels('archlinux'))
        self.assertNotEqual(self.pixels('arch'), self.pixels('linux'))
        self.assertNotEqual(default_windows, self.pixels('windows'))
        for path in self.out.glob('*.png'):
            data = path.read_bytes()
            self.assertEqual(struct.unpack('>II', data[16:24]), (32, 32))
            self.assertEqual(data[24:26], bytes((8, 6)))
        pixels = self.pixels('linux')
        opaque = [(i % 32, i // 32) for i, alpha in enumerate(pixels[3::4]) if alpha]
        self.assertEqual((min(x for x, y in opaque), max(x for x, y in opaque)), (0, 31))
        self.assertEqual((min(y for x, y in opaque), max(y for x, y in opaque)), (8, 23))
        pixels = self.pixels('windows')
        opaque = [(i % 32, i // 32) for i, alpha in enumerate(pixels[3::4]) if alpha]
        self.assertEqual((min(x for x, y in opaque), max(x for x, y in opaque)), (8, 23))
        self.assertEqual((min(y for x, y in opaque), max(y for x, y in opaque)), (0, 31))
        for path in self.local.iterdir():
            if path.suffix in ('.svg', '.png'):
                path.unlink()
        self.build()
        self.assertEqual(default_linux, self.pixels('linux'))
        self.assertEqual(default_windows, self.pixels('windows'))
        self.assertEqual(self.pixels('linux'), self.pixels('arch'))
        self.assertFalse((self.out / 'ubuntu.png').exists())

    def test_duplicate_stems(self):
        rectangle(self.local / 'arch.svg')
        (self.local / 'arch.png').write_bytes(b'invalid')
        with self.assertRaisesRegex(ValueError, 'Duplicate.*arch'):
            self.build()

    def test_invalid_images_name_source(self):
        for extension in ('svg', 'png'):
            with self.subTest(extension=extension):
                path = self.local / f'broken.{extension}'
                path.write_text('invalid image')
                with self.assertRaisesRegex(ValueError, path.name):
                    self.build()
                path.unlink()

    def test_missing_local_directory(self):
        self.local.rmdir()
        self.build()
        self.assertEqual(self.pixels('linux'), self.pixels('arch'))


if __name__ == '__main__':
    unittest.main()
