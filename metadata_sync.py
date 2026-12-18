"""AnkerSync metadata sync: builds the full AnkerGames catalogue feed for Hydra from the
official public API (no browser, no scraping). Every entry's URI points at the local
AnkerSync resolver (http://127.0.0.1:47800/dl/<slug>), which mints a fresh IP-bound
download link at the moment Hydra requests it.

Usage: python metadata_sync.py [--out ankergames.json]
"""
import json, sys, time, urllib.request, argparse

API = 'https://ankergames.net'
RESOLVER = 'http://127.0.0.1:47800'
FEED_NAME = 'AnkerGames Live'


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'AnkerSync/1.0', 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='ankergames.json')
    a = ap.parse_args()
    games = []
    url = API + '/api/v1/games?per_page=100'
    while url:
        j = get(url)
        games.extend(j.get('data', []))
        url = (j.get('links') or {}).get('next')
        time.sleep(0.3)
    dl = []
    for g in games:
        slug = g.get('slug')
        if not slug:
            continue
        ver = g.get('version') or {}
        up = g.get('upstream_version') or {}
        label = str(ver.get('label') or '').strip()
        build = up.get('build_id')
        title = (g.get('title') or slug).strip()
        name = title + (' – ' + label if label else '') + (' / Build ' + str(build) if build else '')
        size = g.get('size_gb')
        date = g.get('updated_at') or g.get('published_at') or ''
        dl.append({
            'title': name,
            'fileSize': (f'{size} GB' if size else ''),
            'uris': [f'{RESOLVER}/dl/{slug}'],
            'uploadDate': date,
            'descriptionHtml': f'<a href="https://ankergames.net/game/{slug}">Open on AnkerGames</a>',
        })
    dl.sort(key=lambda d: d.get('uploadDate') or '', reverse=True)
    feed = {'name': FEED_NAME, 'downloads': dl}
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump(feed, f, ensure_ascii=False, separators=(',', ':'))
    print(f'wrote {a.out}: {len(dl)} entries, {len(json.dumps(feed))} bytes')


if __name__ == '__main__':
    main()
