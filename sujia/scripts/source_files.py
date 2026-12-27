"""Read individual source scans on demand. Rendered tiles stay local."""
from functools import lru_cache
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
CONFIG = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'ClosedRailwayMap/sources.json'


@lru_cache
def catalogue():
    lines = (ROOT/'resources/sources.sha256').read_text('utf8').splitlines()
    return {line[66:]: line[:64] for line in lines}


def settings():
    if not CONFIG.is_file():
        raise FileNotFoundError(f'未配置制图原件目录 {CONFIG}，请参阅项目交接手册。')
    return json.loads(CONFIG.read_text('utf8'))


def browse_url(name):
    if name not in catalogue():
        return None
    url = settings().get('url')
    if url:
        return quote(url.rstrip('/')+'/'+name, safe=':/')


def source(path, digest=None):
    """Prefer a local original when present, verify before decoding either copy."""
    name = path.relative_to(ROOT).as_posix()
    expected = digest or catalogue().get(name)
    if path.is_file():
        data = path.read_bytes()
    else:
        if name not in catalogue():
            raise FileNotFoundError(path)
        config = settings()
        remote = config['remote'].rstrip('/')+'/'+name
        cmd = [config.get('rclone', 'rclone'), 'cat', remote, '--retries', '3']
        data = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    if expected and hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'制图原件校验失败，请核对来源和配准记录 {name}')
    return BytesIO(data)
