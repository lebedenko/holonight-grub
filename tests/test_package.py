#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the shipped Bash entry point using private filesystem fixtures."""
import importlib.util
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.grub = self.root / 'boot/grub'
        self.grub.mkdir(parents=True)
        (self.grub / 'grub.cfg').write_text('original generated config\n')
        self.config = self.root / 'etc/default/grub'
        self.config.parent.mkdir(parents=True)
        self.config.write_text('GRUB_THEME="old"\nGRUB_GFXMODE=1920x1080\n')
        self.dropins = self.config.with_name('grub.d')
        self.dropins.mkdir()
        self.dest = self.grub / 'themes/holonight'
        self.bundle = self.root / 'bundle with spaces'
        self.theme = self.bundle / 'theme'
        (self.theme / 'icons').mkdir(parents=True)
        (self.theme / 'licenses').mkdir()
        (self.theme / 'theme.txt').write_text('desktop-image: "wallpaper.png"\n')
        (self.theme / 'wallpaper.png').write_bytes(b'png')
        (self.theme / 'inter-20.pf2').write_bytes(b'font')
        (self.theme / 'inter-24.pf2').write_bytes(b'font')
        (self.theme / 'icons/linux.png').write_bytes(b'icon')
        self.script = self.bundle / 'install.sh'
        script = (ROOT / 'scripts/install.sh').read_text()
        # No runtime path override is exposed by the distributed installer.
        script = script.replace('grub=/boot/grub', f'grub={self.grub}')
        script = script.replace('config=/etc/default/grub', f'config={self.config}')
        script = script.replace('dropins=/etc/default/grub.d', f'dropins={self.dropins}')
        script = script.replace('[[ $EUID == 0 ]]', '[[ 0 == 0 ]]')
        script = script.replace('chown -R 0:0', 'true')
        for command in ('update-grub', 'grub-mkconfig'):
            script = script.replace(f'command -v {command}',
                                    f'command -v {self.root}/bin/{command}')
        self.script.write_text(script)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        self.command('update-grub')

    def command(self, name, fail=False):
        p = self.bin / name
        p.write_text('#!/bin/bash\necho ' + name + ' >> "' + str(self.root / 'calls') + '"\n'
                     + 'echo regenerated > "' + str(self.grub / 'grub.cfg') + '"\n'
                     + ('exit 1\n' if fail else 'exit 0\n'))
        p.chmod(0o755)

    def run_installer(self, *args, success=True):
        env = dict(os.environ, PATH=f'{self.bin}:/usr/bin:/bin')
        result = subprocess.run(['bash', str(self.script), *args], cwd='/', env=env,
                                text=True, capture_output=True)
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def test_install_reinstall_and_complete_uninstall(self):
        self.run_installer()
        self.assertIn('# Disabled by HoloNight: GRUB_THEME="old"', self.config.read_text())
        self.assertIn('GRUB_GFXMODE=1920x1080', self.config.read_text())
        (self.dest / 'icons/custom.png').write_bytes(b'custom')
        self.run_installer()
        self.assertEqual(self.config.read_text().count('# BEGIN HOLONIGHT MANAGED'), 1)
        self.assertEqual((self.dest / 'icons/custom.png').read_bytes(), b'custom')
        (self.theme / 'theme.txt').unlink()
        with self.config.open('a') as f:
            f.write('GRUB_THEME="later"\n')
        self.run_installer('--uninstall')
        self.assertFalse(self.dest.exists())
        self.assertNotIn('# BEGIN HOLONIGHT', self.config.read_text())
        self.assertIn('# Disabled by HoloNight: GRUB_THEME="later"', self.config.read_text())
        self.run_installer('--uninstall')

    def test_uninstall_without_ownership_preserves_other_theme(self):
        other = self.dest.with_name('other') / 'theme.txt'
        other.parent.mkdir(parents=True)
        other.write_text('another theme\n')
        drop = self.dropins / '50-theme.cfg'
        drop.write_text(f'GRUB_THEME="{other}"\n')
        paths = (self.config, drop, other, self.grub / 'grub.cfg')
        original = [path.read_bytes() for path in paths]

        self.run_installer('--uninstall')
        self.assertEqual([path.read_bytes() for path in paths], original)
        self.assertFalse((self.root / 'calls').exists())
        (self.bin / 'update-grub').unlink()
        self.run_installer('--uninstall')

    def test_uninstall_with_only_managed_config_cleans_up(self):
        with self.config.open('a') as config:
            config.write('# BEGIN HOLONIGHT MANAGED\nGRUB_THEME="holonight"\n# END HOLONIGHT MANAGED\n')
        self.run_installer('--uninstall')
        self.assertNotIn('HOLONIGHT MANAGED', self.config.read_text())
        self.assertTrue((self.root / 'calls').exists())

    def test_dropins_disable_theme_and_reject_terminal_override(self):
        drop = self.dropins / '99-custom.cfg'
        drop.write_text('GRUB_THEME="other"\nGRUB_TERMINAL_OUTPUT=console\n')
        original = self.config.read_bytes()
        self.run_installer(success=False)
        self.assertEqual(self.config.read_bytes(), original)
        self.assertFalse(self.dest.exists())
        drop.write_text('GRUB_THEME="other"\n')
        self.run_installer()
        self.assertTrue(drop.read_text().startswith('# Disabled by HoloNight:'))

    def test_regeneration_failure_restores_config_assets_and_grub_cfg(self):
        self.run_installer()
        (self.dest / 'icons/custom.png').write_bytes(b'custom')
        config = self.config.read_bytes()
        generated = (self.grub / 'grub.cfg').read_bytes()
        self.command('update-grub', fail=True)
        self.run_installer('--uninstall', success=False)
        self.assertEqual(self.config.read_bytes(), config)
        self.assertEqual((self.grub / 'grub.cfg').read_bytes(), generated)
        self.assertEqual((self.dest / 'icons/custom.png').read_bytes(), b'custom')
        self.assertEqual(list(self.grub.glob('.holonight-transaction.*')), [])

    def test_first_install_failure_leaves_no_theme(self):
        self.command('update-grub', fail=True)
        self.run_installer(success=False)
        self.assertFalse(self.dest.exists())
        self.assertEqual((self.grub / 'grub.cfg').read_text(), 'original generated config\n')

    def test_rejects_unknown_directory_and_symlink(self):
        self.dest.mkdir(parents=True)
        self.run_installer(success=False)
        self.dest.rmdir()
        self.dest.symlink_to(self.theme, target_is_directory=True)
        self.run_installer(success=False)
        self.assertTrue(self.dest.is_symlink())

    def test_arguments_and_layout(self):
        self.run_installer('--help')
        self.run_installer('--unknown', success=False)
        self.run_installer('--uninstall', 'extra', success=False)
        (self.grub / 'grub.cfg').unlink()
        self.run_installer(success=False)

    def test_missing_resources_rejected(self):
        (self.theme / 'wallpaper.png').unlink()
        self.run_installer(success=False)
        self.assertFalse(self.dest.exists())

    def test_fallback_command(self):
        (self.bin / 'update-grub').unlink()
        self.command('grub-mkconfig')
        self.run_installer()
        self.assertEqual((self.root / 'calls').read_text(), 'grub-mkconfig\n')

    def test_copy_failure_preserves_previous_state(self):
        self.run_installer()
        before = self.config.read_bytes()
        cp = self.bin / 'cp'
        cp.write_text('#!/bin/bash\nfor arg; do case "$arg" in */theme/.) exit 1;; esac; done\nexec /usr/bin/cp "$@"\n')
        cp.chmod(0o755)
        self.run_installer(success=False)
        self.assertEqual(self.config.read_bytes(), before)
        self.assertTrue((self.dest / 'theme.txt').is_file())
        self.assertEqual(list(self.grub.glob('.holonight-transaction.*')), [])

    def test_install_and_reinstall_without_source_ownership_preservation(self):
        cp = self.bin / 'cp'
        cp.write_text('''#!/bin/bash
packaged_theme=0
preserve_ownership=1
for arg; do
    case "$arg" in
        */theme/.) packaged_theme=1 ;;
        --no-preserve=ownership) preserve_ownership=0 ;;
    esac
done
if (( packaged_theme && preserve_ownership )); then
    echo 'cp: failed to preserve ownership: Operation not permitted' >&2
    exit 1
fi
exec /usr/bin/cp "$@"
''')
        cp.chmod(0o755)
        self.run_installer()
        self.assertEqual((self.dest / 'wallpaper.png').read_bytes(), b'png')
        (self.dest / 'icons/custom.png').write_bytes(b'custom')
        (self.theme / 'wallpaper.png').write_bytes(b'updated png')
        self.run_installer()
        self.assertEqual((self.dest / 'wallpaper.png').read_bytes(), b'updated png')
        self.assertEqual((self.dest / 'icons/custom.png').read_bytes(), b'custom')
        self.assertEqual(self.config.read_text().count('# BEGIN HOLONIGHT MANAGED'), 1)
        self.assertEqual(list(self.grub.glob('.holonight-transaction.*')), [])

    def test_partial_configuration_write_failure_rolls_back(self):
        drop = self.dropins / '50-theme.cfg'
        drop.write_text('GRUB_THEME="other"\n')
        before = self.config.read_bytes()
        cat = self.bin / 'cat'
        cat.write_text('#!/bin/bash\ncase "$1" in */new-1) exit 1;; esac\nexec /usr/bin/cat "$@"\n')
        cat.chmod(0o755)
        self.run_installer(success=False)
        self.assertEqual(self.config.read_bytes(), before)
        self.assertEqual(drop.read_text(), 'GRUB_THEME="other"\n')
        self.assertFalse(self.dest.exists())

    def test_font_override_rejected_and_dropin_rollback(self):
        drop = self.dropins / '50-font.cfg'
        drop.write_text('GRUB_FONT="different.pf2"\n')
        self.run_installer(success=False)
        drop.write_text('GRUB_THEME="old-dropin"\n')
        self.command('update-grub', fail=True)
        self.run_installer(success=False)
        self.assertEqual(drop.read_text(), 'GRUB_THEME="old-dropin"\n')

    def test_nine_slice_and_theme_symlink_validation(self):
        (self.theme / 'theme.txt').write_text('item_pixmap_style = "normal_*.png"\n')
        (self.theme / 'normal_c.png').write_bytes(b'png')
        self.run_installer(success=False)
        (self.theme / 'theme.txt').write_text('desktop-image: "wallpaper.png"\n')
        (self.theme / 'link').symlink_to(self.config)
        self.run_installer(success=False)

    def test_non_root_rejected(self):
        self.script.write_text(self.script.read_text().replace('[[ 0 == 0 ]]', '[[ 1 == 0 ]]'))
        self.run_installer(success=False)
        self.run_installer('--help')

    def test_archive_contents_and_permissions(self):
        spec = importlib.util.spec_from_file_location('packaging', ROOT / 'scripts/package.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        output = self.root / 'holonight-grub.tar.gz'
        output.write_bytes(b'old archive')
        module.package(self.theme, output)
        with tarfile.open(output) as tar:
            names = tar.getnames()
            self.assertEqual(tar.getmember('install.sh').mode, 0o755)
            for name in ('GPL-3.0-or-later.txt', 'OFL-1.1.txt', 'Inter-OFL.txt', 'Rajdhani-OFL.txt'):
                self.assertIn('theme/licenses/' + name, names)
            self.assertIn('theme/icons/linux.png', names)
            self.assertTrue(all(n == 'install.sh' or n == 'theme' or n.startswith('theme/') for n in names))


if __name__ == '__main__':
    unittest.main()
