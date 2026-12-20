"""Check a catalog and download a verified ZIP without modifying the card."""
import argparse
import hashlib
import json
from http.client import HTTPException
import re
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import urlopen


def version(value):
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', value):
        raise ValueError(value)
    return tuple(map(int, value.split('.')))


def fetch(url, key, installed, os_version, output):
    with urlopen(url, timeout=20) as response:
        data = json.loads(response.read(4 * 1024**2))
        base = response.url
    if data['schema_version'] != 1 or not re.fullmatch('[a-z][a-z0-9-]{0,47}', key):
        raise ValueError('Invalid schema or id')
    item, = [t for t in data['themes'] if t['id'] == key]
    if 'min_os_version' in item and (not os_version or version(os_version) < version(item['min_os_version'])):
        return 'incompatible or unknown OS version'
    latest = version(item['version'])
    if installed and latest <= version(installed):
        return 'up to date'
    path = item['download']
    if not re.fullmatch(r'packages/[a-z0-9.-]+\.zip', path) or not 0 < item['size'] <= 68 * 1024**2:
        raise ValueError('Invalid package metadata')
    sources = [urljoin(base, path)]
    for mirror in item.get('mirrors', []):
        if isinstance(mirror, str) and mirror.startswith('https://'):
            sources.append(mirror)
    for source in sources:
        try:
            with urlopen(source, timeout=30) as response:
                content = response.read(item['size'] + 1)
            if len(content) != item['size'] or hashlib.sha256(content).hexdigest() != item['sha256']:
                raise ValueError('Invalid package integrity')
            break
        except (OSError, HTTPException, ValueError) as error:
            failure = error
    else:
        raise failure
    target = output / Path(path).name
    with target.open('xb') as stream:
        stream.write(content)
    return target


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('url')
    cli.add_argument('key')
    cli.add_argument('--installed')
    cli.add_argument('--os-version')
    print(fetch(**vars(cli.parse_args()), output=Path.cwd()))
