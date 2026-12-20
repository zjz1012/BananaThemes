"""Append-only release archive. Restore every historic package before deploying Pages."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

TAG = 'packages-v1'
PACKAGES = Path('dist/packages')


def gh(*args):
    return subprocess.check_output(['gh', *args], text=True)


def inventory():
    release = json.loads(gh('release', 'view', TAG, '--json', 'databaseId,isDraft'))
    if release['isDraft']:
        raise RuntimeError('Release is not public')
    path = 'repos/{owner}/{repo}/releases/%s/assets?per_page=100' % release['databaseId']
    pages = json.loads(gh('api', '--paginate', '--slurp', path))
    return {a['name']: a['digest'] for page in pages for a in page if a['name'].endswith('.zip')}


def digest(path):
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    if not re.fullmatch(r'[a-z0-9.-]+-' + sha[:12] + r'\.zip', path.name):
        raise ValueError(f'Invalid package filename: {path.name}')
    return 'sha256:' + sha


def main():
    existing = inventory()
    current = {p.name: digest(p) for p in PACKAGES.glob('*.zip')}
    for name in current.keys() & existing.keys():
        if current[name] != existing[name]:
            raise RuntimeError(f'Archive conflict: {name}')
    missing = current.keys() - existing.keys()
    if missing:
        gh('release', 'upload', TAG, *(str(PACKAGES / name) for name in sorted(missing)))
    if existing.keys() - current.keys():
        gh('release', 'download', TAG, '--pattern', '*.zip', '--skip-existing', '--dir', str(PACKAGES))
    expected = existing | current
    if inventory() != expected or {p.name: digest(p) for p in PACKAGES.glob('*.zip')} != expected:
        raise RuntimeError('Release and Pages package sets differ')
    print(f'{len(current)} current packages, {len(expected)} archived')


if __name__ == '__main__':
    main()
