#!/usr/bin/env python3
"""Run the CRM locally, or prepare a smaller static copy for private hosting."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / 'sujia/scripts'
CACHE = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache') / 'ClosedRailwayMap/local'
TEMPLATE = SCRIPTS / 'webmap.html'


sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPTS))
from source_files import browse_url


def prepare(rebuild):
    required = ['map.json', 'hhy-maps.json', 'chih.json', 'chih', 'hd', 'joint', 'hhy-ten', 'hhy-joint',
                'h16.webp', 'h7.webp', 'ams.webp', 'city.webp', 'nh51-9.webp', 'nh51-10.webp']
    required.extend(f'S{i}.webp' for i in range(1,9))
    cmd = [sys.executable, '-B', str(SCRIPTS/'webmap.py'), '--out', str(CACHE)]
    if not rebuild and all((CACHE/name).exists() for name in required):
        cmd.append('--ui-only')
    else:
        print('正在生成地图缓存，首次切图需要几分钟。', flush=True)
    subprocess.run(cmd, check=True)


def page():
    # One build's versions for the entry point, its imports, and the map data.
    versions = json.loads((CACHE/'versions.json').read_text('utf8'))
    html = TEMPLATE.read_text('utf8')
    imports = {}
    for name, version in versions.items():
        if name.endswith(('.css', '.js')):
            url = f'{name}?v={version}'
            html = html.replace(f'="{name}"', f'="{url}"')
            if name.endswith('.js'):
                imports['./'+name] = './'+url
    def encode(obj):
        return json.dumps(obj, separators=(',', ':')).replace('<', r'\u003c')
    html = html.replace('<!-- asset versions -->',
                        f'<script type="importmap">{encode({"imports": imports})}</script>\n'
                        f'<script type="application/json" id="versions">{encode(versions)}</script>')
    return html.encode('utf8')


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # Never let the browser infer a freshness lifetime from Last-Modified.
        if not self.path.startswith('/source/'):
            self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    # Serve just the map assets. Never expose the project root, sources or scan folders.
    def send_head(self):
        path = urlsplit(self.path).path
        if path.startswith('/source/'):
            # Documentation links only. OpenList handles authentication and content.
            try:
                url = browse_url(unquote(path[len('/source/'):]))
            except FileNotFoundError:
                url = None
            if not url:
                self.send_error(404)
                return None
            self.send_response(302)
            self.send_header('Location', url)
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            return None
        if path in ('/', '/index.html'):
            body = page()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            return BytesIO(body)
        asset = Path(self.translate_path(self.path)).resolve()
        if CACHE.resolve() not in asset.parents or not asset.is_file() or asset.suffix not in {
            '.css', '.js', '.json', '.geojson', '.webp', '.kml', '.gpx', '.csv'
        }:
            self.send_error(404)
            return None
        return super().send_head()


def compress(pair):
    # The print scans and the local cache stay untouched. Preserve tile dimensions and alpha.
    from PIL import Image
    src, dst = pair
    with Image.open(src) as im:
        im.save(dst, 'WEBP', quality=67, method=4)
    if dst.stat().st_size >= src.stat().st_size:
        shutil.copyfile(src, dst)


def export_site(dest):
    dest = dest.resolve()
    if dest == ROOT or ROOT in dest.parents or dest == CACHE.resolve() or CACHE.resolve() in dest.parents:
        raise SystemExit('发布目录应位于仓库和本地地图缓存之外。')
    dest.mkdir(parents=True, exist_ok=True)
    if any(dest.iterdir()):
        raise SystemExit('请指定新的空目录，避免把旧文件一起发布。')
    jobs = []
    for src in CACHE.rglob('*'):
        if src.is_symlink() or not src.is_file() or src.suffix == '.html' or src.name == 'versions.json':
            continue
        dst = dest/src.relative_to(CACHE)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.match('17-*.webp'):
            jobs.append((src, dst))
        else:
            shutil.copyfile(src, dst)
    with ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        list(pool.map(compress, jobs))
    (dest/'index.html').write_bytes(page())
    print('发布目录', dest)


def main():
    parser = argparse.ArgumentParser(description='ClosedRailwayMap 本地地图服务')
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--rebuild', action='store_true', help='重新生成图层和地图数据')
    parser.add_argument('--export', type=Path, help='仅生成私有站点用的静态文件，目录须在仓库外')
    args = parser.parse_args()
    prepare(args.rebuild)
    if args.export:
        export_site(args.export)
        return
    with ThreadingHTTPServer(('127.0.0.1', args.port), partial(Handler, directory=str(CACHE))) as server:
        print(f'ClosedRailwayMap http://127.0.0.1:{server.server_port}/', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
