"""Generate screenshots with the pinned BananaLinux checkout and embed its editor."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from build import ROOT, build


def studio(source, out, items):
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
    # Keep the editor independent of cached copies of the device feed.
    packages = [{k: t[k] for k in ('id', 'download', 'sha256')} for t in items]
    loader = (ROOT / 'website/import.js').read_text(encoding='utf8')
    js = js.replace(hook, loader.replace('/*PACKAGES*/[]', json.dumps(packages)))
    app.write_text(js, encoding='utf8')
    page = target / 'index.html'
    def version(match):
        path = match[1]
        digest = hashlib.sha256((target / path).read_bytes()).hexdigest()[:16]
        return f'"{path}?v={digest}"'
    html = re.sub(r'"([a-zA-Z0-9_./-]+\.(?:js|css))"', version, page.read_text(encoding='utf8'))
    page.write_text(html, encoding='utf8')


def render(source, editor):
    out = ROOT / 'dist'
    data = build()
    studio(editor, out, data['themes'])
    dest = out / 'shots'
    dest.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        fx = Path(temp) / 'fixture'
        subprocess.run(['bash','ui/tests/fixture.sh',fx], cwd=source, check=True)
        for item in data['themes']:
            key = item['id']
            # Render exactly what a user installs, including resource exclusions.
            installed = Path(temp) / 'installed' / key
            with zipfile.ZipFile(out / item['download']) as archive:
                archive.extractall(installed)
            theme = installed / item['entry']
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
