"""Generate screenshots with the pinned BananaLinux checkout and embed its editor."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from build import ROOT, build


def studio(source, out):
    target = out / 'studio'
    shutil.copytree(source / 'tools/theme-studio', target, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('tests', '*.py', '*.cpp', '*.sh'))
    shutil.copyfile(source / 'LICENSE', target / 'LICENSE.txt')
    if not (target / 'locales/messages.js').is_file() or not (target / 'i18n.js').is_file():
        raise RuntimeError('Missing Chinese Studio translations')
    app = target / 'app.js'
    js = app.read_text(encoding='utf8')
    hook = '  offerDraft();'
    if js.count(hook) != 1:
        raise RuntimeError('Review Studio startup integration')
    js = js.replace(hook, (ROOT / 'website/import.js').read_text(encoding='utf8'))
    app.write_text(js, encoding='utf8')


def render(source, editor):
    out = ROOT / 'dist'
    studio(editor, out)
    data = build()
    dest = out / 'shots'
    dest.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        fx = Path(temp) / 'fixture'
        subprocess.run(['bash','ui/tests/fixture.sh',fx], cwd=source, check=True)
        for item in data['themes']:
            key = item['id']
            theme = ROOT / 'themes' / key / item['entry']
            subprocess.run(['ui/banana-ui','--headless',str(dest / (key+'-')),
                            '--size','640x480','--assets','ui/assets/rnds','--banana','ui/assets/banana',
                            '--systems','system/rootfs/etc/banana/systems.conf',
                            '--roms',fx/'roms','--data',fx/'data','--theme',theme,
                            '--script','home 0; wait 1000; shot home; press a; wait 1000; shot lib'],
                           cwd=source, check=True, timeout=60)
            for view in ('home','lib'):
                for side in ('top','bot'):
                    path = dest / f'{key}-{view}-{side}.png'
                    if path.read_bytes()[:8] != b'\x89PNG\r\n\x1a\n':
                        raise ValueError(path)
    build()


if __name__ == '__main__':
    render(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
