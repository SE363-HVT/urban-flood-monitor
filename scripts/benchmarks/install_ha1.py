"""Download the HA1 AllSyn pair. Only verify_ha1 --activate enables serving."""
import hashlib
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

REV = 'a602095b4582e59945a3b2e4c877cb5a15956bdb'
REPO = 'RyanWithIT/radinet-v2-ha-checkpoints'
ROOT = Path(__file__).resolve().parents[2] / 'AI' / 'local_ha' / REV
ACTIVE = ROOT / 'active.json'


def inventory():
    lock = json.loads(Path(__file__).with_name('ha1_files.json').read_bytes())
    if lock['revision'] != REV or len(lock['files']) != 14:
        raise ValueError('Invalid HA1 inventory')
    for item in lock['files']:
        path = Path(item['rfilename'])
        yield item, ROOT / path.parts[1] / path.name


def valid(item, path):
    if not path.is_file() or path.stat().st_size != item['size']:
        return False
    if 'lfs' in item:
        digest = hashlib.sha256()
        with path.open('rb') as stream:
            for block in iter(lambda: stream.read(1048576), b''):
                digest.update(block)
        return digest.hexdigest() == item['lfs']['sha256']
    header = f"blob {item['size']}\0".encode()
    return hashlib.sha1(header + path.read_bytes()).hexdigest() == item['blobId']


def verify():
    for item, path in inventory():
        if not valid(item, path):
            raise ValueError(f'HA1 missing or corrupt: {path.name}')
    return {'revision': REV, 'phobert': str(ROOT / 'phobert'), 'bartpho': str(ROOT / 'bartpho')}


def active_pair():
    if not ACTIVE.is_file() or json.loads(ACTIVE.read_bytes()).get('revision') != REV:
        return {}
    return verify()


def install(pair):
    import requests
    item, dst = pair
    if valid(item, dst):
        return
    if dst.exists():
        raise ValueError(f'Existing checkpoint differs: {dst}')
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + '.part')
    url = f"https://huggingface.co/{REPO}/resolve/{REV}/{item['rfilename']}"
    with requests.get(url, stream=True, timeout=(20, 180)) as response:
        response.raise_for_status()
        with tmp.open('wb') as stream:
            for chunk in response.iter_content(1048576):
                stream.write(chunk)
    if not valid(item, tmp):
        raise ValueError(f'Digest mismatch: {dst.name}')
    tmp.rename(dst)


if __name__ == '__main__':
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(install, inventory()))
    print('Verified', verify()['revision'])
