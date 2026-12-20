import json
import shutil
import tempfile
import threading
import unittest
import zipfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from scripts.build import ROOT, build, package
from scripts.fetch import fetch


class Catalog(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / 'themes/banana-dusk'
        shutil.copytree(ROOT / 'themes/banana-dusk', self.folder)
        shutil.copytree(ROOT / 'website', self.root / 'website')
        self.entry = self.folder / 'banana-dusk.json'

    def test_layout(self):
        m = self.folder / 'manifest.json'
        meta = json.loads(m.read_text(encoding='utf8'))
        meta['type'] = 'layout'
        m.write_text(json.dumps(meta))
        self.entry.write_text('// comment\n{"name":"Banana Dusk","screens":{"home":{"top":[{"src":"banana-dusk/a.png"}]}}}')
        with self.assertRaisesRegex(ValueError, 'Missing resource'):
            package(self.folder)
        asset = self.folder / 'banana-dusk/a.png'
        asset.parent.mkdir()
        asset.write_bytes(b'test')
        self.assertEqual(package(self.folder)[0]['type'], 'layout')

    def test_invalid(self):
        self.entry.write_text('{}')
        with self.assertRaises(ValueError):
            package(self.folder)

    def test_download(self):
        data = build(self.root)
        self.assertEqual(data, build(self.root))
        web = self.root / 'dist'
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(web)))
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        url = f'http://127.0.0.1:{server.server_port}/index.json'
        check = partial(fetch, url, 'banana-dusk', output=self.root)
        item = data['themes'][0]
        item.update(version='1.10.0', min_os_version='1.2.0')
        (web / 'index.json').write_text(json.dumps(data))
        self.assertIn('incompatible', check(None, '1.1.0'))
        self.assertEqual(check('1.10.0','1.2.0'), 'up to date')
        with zipfile.ZipFile(check('1.9.0','1.2.0')) as archive:
            self.assertEqual(archive.namelist(), [self.entry.name])
            self.assertEqual(archive.read(self.entry.name), self.entry.read_bytes())
        (web / item['download']).write_bytes(b'x' * item['size'])
        with self.assertRaisesRegex(ValueError, 'integrity'):
            check(None, '1.2.0')
