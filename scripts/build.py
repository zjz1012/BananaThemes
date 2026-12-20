"""Build a static BananaOS catalog. Python 3.11+, standard library."""
import hashlib
import io
import json
import os
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/', re.S)
VERSION = r'(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse(path, comments=False):
    raw = path.read_text(encoding="utf-8-sig")
    if comments:
        raw = TOKEN.sub(lambda m: ' ' if m[0].startswith('/') else m[0], raw)
    data = json.loads(raw)
    require(isinstance(data, dict), f"Expected object in {path}")
    return data


def references(obj):
    if isinstance(obj, list):
        for child in obj:
            yield from references(child)
    elif isinstance(obj, dict):
        for key, value in obj.items():
            if key in ('src', 'fallback') and isinstance(value, str) and value:
                if not value.startswith(('=', '{')) and '{' not in value:
                    yield value
            yield from references(value)


def package(folder):
    key = folder.name
    require(re.fullmatch('[a-z][a-z0-9-]{0,47}', key) and key != 'manifest', 'Invalid id')
    meta = parse(folder / 'manifest.json')
    entry = key + '.json'
    require(meta.get('id') == key and meta.get('entry') == entry, 'Incorrect id or entry')
    for field in ('name', 'version', 'author', 'description', 'license', 'type'):
        require(isinstance(meta.get(field), str) and meta[field].strip(), f'Missing {field}')
    for field in ('version', 'min_os_version'):
        require(re.fullmatch(VERSION, meta.get(field, '0.0.0')), f'Invalid {field}')
    theme = parse(folder / entry, True)
    require(theme.get('name') == meta['name'], 'Name mismatch')
    if 'screens' in theme:
        require(meta['type'] == 'layout' and isinstance(theme['screens'], dict)
                and theme['screens'], 'Invalid layout')
    else:
        require(meta['type'] == 'color' and ('accent' in theme or 'colors' in theme), 'Invalid color theme')

    files = {}
    seen = set()
    for path in sorted(folder.rglob('*')):
        require(not path.is_symlink(), 'Symlinks are forbidden')
        if not path.is_file() or path.name == 'manifest.json' and path.parent == folder:
            continue
        name = path.relative_to(folder).as_posix()
        require(name == entry or name.startswith(key + '/'), f'Unexpected file {name}')
        require(not re.search(r'[\\:*?"<>|]', name) and name.casefold() not in seen
                and all(not part.endswith((' ', '.')) for part in name.split('/')), name)
        seen.add(name.casefold())
        files[name] = path
    require(sum(p.stat().st_size for p in files.values()) <= 64 * 1024**2, 'Package exceeds 64 MiB')
    # Explicit opt-out only: expressions can construct paths at runtime.
    for name in meta.get('exclude', []):
        require(name in files and name.startswith(key + '/') and name.endswith('.jpg'),
                f'Invalid wallpaper exclusion {name}')
        require(name not in json.dumps(theme, ensure_ascii=False), f'Referenced wallpaper {name}')
        del files[name]
    for ref in references(theme):
        require(ref in files, f'Missing resource {ref}')
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as archive:
        for name, path in files.items():
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), zipfile.ZIP_DEFLATED)
    content = buffer.getvalue()
    digest = hashlib.sha256(content).hexdigest()
    url = f"packages/{key}-{meta['version']}-{digest[:12]}.zip"
    item = {k: meta[k] for k in ('id','entry','version','name','description','author','license','type','min_os_version') if k in meta}
    accent = theme.get('accent')
    palette = [accent.get('base') if isinstance(accent, dict) else accent] + [theme.get('colors', {}).get(k) for k in ('screenBg','panelBody','muted','ink')]
    item.update(download=url, size=len(content), sha256=digest,
                palette=[v for v in palette if isinstance(v,str) and re.fullmatch('#[a-fA-F0-9]{6}', v)])
    return item, content


def build(root=ROOT, output=None):
    output = output or root / 'dist'
    (output / 'packages').mkdir(parents=True, exist_ok=True)
    items = []
    for folder in sorted((root / 'themes').iterdir()):
        require(folder.is_dir() and not folder.is_symlink(), str(folder))
        try:
            item, content = package(folder)
        except Exception as error:
            raise ValueError(f'{folder.name}: {error}') from error
        (output / item['download']).write_bytes(content)
        key = item['id']
        if all((output / 'shots' / f'{key}-{view}-{side}.png').exists()
               for view in ('home', 'lib') for side in ('top', 'bot')):
            item['preview'] = f'shots/{key}-'
        repository = os.environ.get('THEME_RELEASE_REPO')
        if repository:
            item['mirrors'] = [f"https://github.com/{repository}/releases/download/packages-v1/{Path(item['download']).name}"]
        items.append(item)
        print(item['id'], item['version'], item['size'])
    require(items, 'No themes')
    data = dict(schema_version=1, themes=items)
    html = (root / 'website/index.html').read_text(encoding='utf8')
    if (output / 'studio/index.html').exists():
        data['studio'] = 'studio/'
        data['studioVersion'] = hashlib.sha256((output / 'studio/index.html').read_bytes()).hexdigest()[:16]
    embedded = json.dumps(data).replace('<', r'\u003c')
    (output / 'index.html').write_text(html.replace('/*CATALOG*/null', embedded), encoding='utf8')
    (output / 'index.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8', newline='\n')
    return data


if __name__ == '__main__':
    build()
