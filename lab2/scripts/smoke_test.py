#!/usr/bin/env python3
import argparse
import urllib.error
import urllib.parse
import urllib.request
import uuid
import time

parser = argparse.ArgumentParser()
parser.add_argument('--url', default='http://127.0.0.1:8080')
parser.add_argument('--existing-title', help='Проверить фильм после перезапуска')
args = parser.parse_args()
base = args.url.rstrip('/')

def get(path):
    with urllib.request.urlopen(base + path, timeout=5) as response:
        return response.read().decode()

deadline = time.monotonic() + 90
while True:
    try:
        if '"ready"' in get('/health'):
            break
    except (OSError, urllib.error.URLError):
        pass
    if time.monotonic() >= deadline:
        raise SystemExit('Приложение не готово; проверьте docker compose logs')
    time.sleep(1)
assert 'Кино-рулетка' in get('/')
assert 'draw-title' in get('/draw')
if args.existing_title:
    assert args.existing_title in get('/')
    print('OK: фильм сохранился:', args.existing_title)
else:
    title = 'Smoke-' + uuid.uuid4().hex
    data = urllib.parse.urlencode({'title': title, 'year': 2020, 'genre': 'Тест'}).encode()
    with urllib.request.urlopen(urllib.request.Request(base + '/movies', data=data), timeout=5) as response:
        assert title in response.read().decode()
    assert title in get('/')
    print('OK: главная страница, выбор и добавление фильма; название:', title)
    print('После перезапуска: python3 scripts/smoke_test.py --existing-title', title)
