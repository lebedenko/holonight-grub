#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Disposable ISO/QEMU preview; no host block devices or network."""
import argparse
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]

class QMP:
    def __init__(self, path):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(10)
        self.sock.connect(str(path))
        self.stream = self.sock.makefile('rwb', buffering=0)
        self.read()
        self.command('qmp_capabilities')

    def read(self):
        line = self.stream.readline()
        if not line:
            raise RuntimeError('QEMU closed QMP')
        return json.loads(line)

    def command(self, name, **arguments):
        self.stream.write((json.dumps({'execute': name, 'arguments': arguments}) + '\n').encode())
        while True:
            reply = self.read()
            if 'error' in reply:
                raise RuntimeError(reply['error'])
            if 'return' in reply:
                return reply['return']

    def key(self, key):
        self.command('human-monitor-command', **{'command-line': f'sendkey {key}'})
        time.sleep(1.5)

    def capture(self, path):
        self.command('screendump', filename=str(path))


def config(resolution, timeout):
    return f'''serial --unit=0 --speed=115200
terminal_output console serial
if [ "$grub_platform" = "efi" ]; then
  insmod efi_gop
else
  insmod vbe
fi
insmod png
insmod gfxmenu
set gfxmode={resolution}x32,auto
videoinfo
loadfont /boot/grub/themes/holonight/inter-20.pf2
loadfont /boot/grub/themes/holonight/inter-24.pf2
loadfont /boot/grub/themes/holonight/rajdhani-40.pf2
set gfxterm_font="Inter Regular 20"
terminal_output gfxterm
set theme=/boot/grub/themes/holonight/theme.txt
export theme
set timeout_style=menu
set timeout={timeout}
set default=0
menuentry 'HoloNight preview: countdown completed' --class linux {{
  echo 'Synthetic entry executed. No operating system or disk was booted.'
  sleep --interruptible 30
}}
submenu 'Advanced options' --class linux {{
  menuentry 'Recovery preview' --class linux {{ echo 'Recovery preview'; sleep 30; }}
  menuentry 'Back with Escape' {{ echo 'Use Escape to return'; sleep 30; }}
}}
menuentry 'Windows preview' --class windows {{ echo 'Synthetic preview'; sleep 30; }}
menuentry 'Firmware preview' --class firmware {{ echo 'Synthetic preview'; sleep 30; }}
menuentry 'Entry without a matching icon' --class unmatched {{ echo 'Synthetic preview'; sleep 30; }}
menuentry 'A deliberately long boot entry title to exercise native menu clipping at every supported resolution' {{ echo 'Synthetic preview'; sleep 30; }}
''' + ''.join(f"menuentry 'Additional preview entry {n}' --class linux {{ echo 'Synthetic preview'; sleep 30; }}\n" for n in range(1, 7))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--firmware', choices=('uefi', 'bios'), default='uefi')
    parser.add_argument('--resolution', default='1920x1080')
    parser.add_argument('--timeout', type=int, default=25)
    parser.add_argument('--capture', action='store_true', help='Headless screenshots and navigation exercise, then exit')
    parser.add_argument('--ovmf-code', type=Path, default=Path('/usr/share/edk2/x64/OVMF_CODE.4m.fd'))
    parser.add_argument('--ovmf-vars', type=Path, default=Path('/usr/share/edk2/x64/OVMF_VARS.4m.fd'))
    args = parser.parse_args()
    if not re.fullmatch(r'[1-9][0-9]{2,3}x[1-9][0-9]{2,3}', args.resolution):
        parser.error('resolution must be WIDTHxHEIGHT, with dimensions from 100 to 9999')
    if not 1 <= args.timeout <= 3600:
        parser.error('timeout must be between 1 and 3600 seconds')
    for tool in ('grub-mkrescue', 'grub-script-check', 'xorriso', 'mformat', 'qemu-system-x86_64'):
        if not shutil.which(tool):
            parser.error(f'missing dependency: {tool}')
    if args.firmware == 'uefi' and not all(p.is_file() for p in (args.ovmf_code, args.ovmf_vars)):
        parser.error('OVMF files unavailable; supply --ovmf-code and --ovmf-vars')
    evidence = ROOT / 'build/evidence' / f'{args.firmware}-{args.resolution}'
    evidence.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='holonight-grub-') as tmp:
        work = Path(tmp)
        grub = work / 'iso/boot/grub'
        grub.mkdir(parents=True)
        shutil.copytree(ROOT / 'build/theme', grub / 'themes/holonight')
        cfg = grub / 'grub.cfg'
        cfg.write_text(config(args.resolution, args.timeout))
        subprocess.run(['grub-script-check', str(cfg)], check=True)
        shutil.copy2(cfg, evidence / 'grub.cfg')
        with (evidence / 'iso.log').open('w') as log:
            subprocess.run(['grub-mkrescue', '-o', str(work / 'preview.iso'), str(work / 'iso')], stdout=log, stderr=log, check=True)
        width, height = args.resolution.split('x')
        cmd = ['qemu-system-x86_64', '-machine', 'q35', '-m', '512', '-nic', 'none', '-boot', 'd', '-cdrom', str(work / 'preview.iso'), '-vga', 'none', '-device', f'VGA,xres={width},yres={height}', '-qmp', f'unix:{work}/qmp.sock,server=on,wait=off', '-monitor', 'none', '-serial', f'file:{evidence}/serial.log']
        if args.firmware == 'uefi':
            shutil.copy2(args.ovmf_vars, work / 'vars.fd')
            cmd += ['-drive', f'if=pflash,format=raw,readonly=on,file={args.ovmf_code.resolve()}', '-drive', f'if=pflash,format=raw,file={work}/vars.fd']
        if args.capture:
            cmd += ['-display', 'none']
        with (evidence / 'qemu.log').open('w') as log:
            proc = subprocess.Popen(cmd, stdout=log, stderr=log)
            try:
                if not args.capture:
                    proc.wait()
                    return
                for _ in range(100):
                    if (work / 'qmp.sock').exists():
                        break
                    if proc.poll() is not None:
                        raise RuntimeError(f'QEMU failed; see {evidence}/qemu.log')
                    time.sleep(.1)
                qmp = QMP(work / 'qmp.sock')
                time.sleep(15)
                qmp.capture(evidence / '01-countdown.ppm')
                dimensions = (evidence / '01-countdown.ppm').read_bytes().splitlines()[1].decode()
                if dimensions != f'{width} {height}':
                    raise RuntimeError(f'Firmware did not provide {args.resolution}; screenshot is {dimensions}. See {evidence}')
                qmp.key('down')
                qmp.capture(evidence / '02-canceled.ppm')
                qmp.key('ret')
                qmp.capture(evidence / '03-submenu.ppm')
                qmp.key('esc')
                qmp.key('home')
                for _ in range(5):
                    qmp.key('down')
                qmp.capture(evidence / '04-long-title.ppm')
                qmp.key('up')
                qmp.capture(evidence / '05-unmatched-icon.ppm')
                for _ in range(7):
                    qmp.key('down')
                qmp.capture(evidence / '06-scrolling.ppm')
                qmp.key('esc')
                qmp.command('system_reset')
                time.sleep(15 + args.timeout + 2)
                qmp.capture(evidence / '07-expired.ppm')
                qmp.command('quit')
                proc.wait(timeout=10)
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait(timeout=10)
    print(f'Evidence: {evidence}')

if __name__ == '__main__':
    main()
