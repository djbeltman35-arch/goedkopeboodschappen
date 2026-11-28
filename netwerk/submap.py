#!/usr/bin/env python3
"""Verhuizing naar bespaarvriend.nl: zet een gebouwde site onder een submap (bijv. /tanken/).

Gebruik (laatste stap van de build):
    python3 netwerk/submap.py <bronmap> <uitvoermap> <submap>

Hoe het werkt:
- bespaarvriend.nl/<submap>/* haalt de pagina's via een Netlify-proxy op bij deze site (/<submap>/*).
  Bezoekers en Google zien alleen bespaarvriend.nl: alle waarde komt op één domein.
- Alle interne paden (/gids/..., /api/..., /huisstijl/...) krijgen /<submap>/ ervoor, en alle volledige
  adressen van de oude host worden https://bespaarvriend.nl/<submap>/...
- Op de oude host stuurt elk oud adres met een 301 door naar hetzelfde adres op bespaarvriend.nl.
- Een kleine service worker op de oude host ruimt de oude geïnstalleerde app op, zodat die ook doorstuurt.
"""
import os, re, shutil, sys, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from netwerk import VERHUISD

NIEUW = 'https://bespaarvriend.nl'
TEKST = {'.html', '.htm', '.js', '.mjs', '.css', '.json', '.webmanifest', '.xml', '.txt', '.svg'}
OVERSLAAN = {'.git', 'netwerk', 'outreach', 'social', 'node_modules', 'README.md', 'netlify.toml', '_redirects', '_headers'}
EXTRA_SEG = {'api', '.netlify', 'data.json'}

OPRUIM_SW = """// Deze app is verhuisd naar https://bespaarvriend.nl/%s/
// Ruimt de oude versie op en laadt de pagina opnieuw, zodat de doorverwijzing werkt.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) await caches.delete(k);
  await self.registration.unregister();
  for (const c of await self.clients.matchAll({type: 'window'})) c.navigate(c.url);
})()));
"""


def herschrijf(t, pre, hosts, segs):
    for h, sub in VERHUISD.items():
        t = re.sub(r'https?://' + re.escape(h) + r'(?=/|"|\'|\s|<|\)|$)/?', NIEUW + '/' + sub + '/', t)
    alt = '|'.join(sorted((re.escape(s) for s in segs), key=len, reverse=True))
    # /gids/..., /huisstijl/x.css, /api/..., /sw.js ... (alleen bekende eerste delen, nooit //host)
    t = re.sub(r'(?<=["\'(=`\s,])/(?=(?:' + alt + r')(?:[/?#"\'`)\s,]|$))', '/' + pre + '/', t)
    # Kale "/" in attributen en manifest: naar de startpagina van de submap
    t = re.sub(r'\b(href|src|action)=(["\'])/\2', lambda m: f'{m.group(1)}={m.group(2)}/{pre}/{m.group(2)}', t)
    t = re.sub(r'"(start_url|scope|id|url)"(\s*:\s*)"/"', lambda m: f'"{m.group(1)}"{m.group(2)}"/{pre}/"', t)
    t = re.sub(r'\|\|\s*(["\'])/\1', lambda m: f'|| {m.group(1)}/{pre}/{m.group(1)}', t)
    return t


def regels_prefix(tekst, pre):
    uit = []
    for r in tekst.splitlines():
        if r.strip().startswith('/'):
            delen = r.split()
            delen = [('/' + pre + d) if (d.startswith('/') and not d.startswith('//')) else d for d in delen]
            uit.append(' '.join(delen) if len(delen) > 1 else (r.replace(r.strip(), delen[0]) if delen else r))
        else:
            uit.append(r)
    return '\n'.join(uit)


def main(bron, uit, pre, hosts):
    bron, uit = pathlib.Path(bron).resolve(), pathlib.Path(uit).resolve()
    segs = {p.name for p in bron.iterdir() if p.name not in OVERSLAAN} | EXTRA_SEG
    doel = uit / pre
    if uit != bron:
        if uit.exists():
            shutil.rmtree(uit)
        doel.mkdir(parents=True)
    oude_redirects = (bron / '_redirects').read_text(encoding='utf-8') if (bron / '_redirects').exists() else ''
    oude_headers = (bron / '_headers').read_text(encoding='utf-8') if (bron / '_headers').exists() else ''
    n = 0
    for p in sorted(bron.iterdir()):
        if p.name in OVERSLAAN or p.resolve() == uit or p.suffix == '.py':
            continue
        if p.is_dir():
            shutil.copytree(p, doel / p.name, ignore=shutil.ignore_patterns('*.py', '__pycache__'))
        else:
            shutil.copy2(p, doel / p.name)
    for p in doel.rglob('*'):
        if p.is_file() and p.suffix.lower() in TEKST and p.stat().st_size < 20_000_000:
            t = p.read_text(encoding='utf-8', errors='ignore')
            t2 = herschrijf(t, pre, hosts, segs)
            if t2 != t:
                p.write_text(t2, encoding='utf-8'); n += 1
    # Hoofdmap van de oude host: alleen wat daar moet blijven
    for f in bron.iterdir():
        if f.is_file() and (re.fullmatch(r'google[0-9a-f]+\.html', f.name) or re.fullmatch(r'[0-9a-f]{32}\.txt', f.name)):
            shutil.copy2(f, uit / f.name)
    (uit / 'robots.txt').write_text('User-agent: *\nAllow: /\n', encoding='utf-8')
    (uit / 'sw.js').write_text(OPRUIM_SW % pre, encoding='utf-8')
    regels = [f'# Verhuisd naar {NIEUW}/{pre}/ (Bespaarvriend-netwerk)']
    # [[redirects]] uit netlify.toml (oude adressen) ook onder de submap, vóór de 404-regel
    toml = pathlib.Path('netlify.toml')
    if toml.exists():
        for blok in re.findall(r'\[\[redirects\]\](.*?)(?=\n\s*\[|\Z)', toml.read_text(encoding='utf-8'), re.S):
            van = re.search(r'from\s*=\s*"([^"]+)"', blok); naar = re.search(r'to\s*=\s*"([^"]+)"', blok)
            st = re.search(r'status\s*=\s*(\d+)', blok)
            if van and naar and van.group(1).startswith('/') and not van.group(1).startswith(f'/{pre}/'):
                doelpad = naar.group(1) if naar.group(1).startswith('http') else f'/{pre}' + naar.group(1)
                regels.append(f'/{pre}{van.group(1)}  {doelpad}  {st.group(1) if st else 301}')
    if oude_redirects.strip():
        regels.append(regels_prefix(oude_redirects, pre))
    regels += [f'/{pre}  /{pre}/  301',
               f'/{pre}/api/*  /api/:splat  200',
               f'/{pre}/data.json  /data.json  200',
               f'/{pre}/*  /{pre}/404.html  404' if (doel / '404.html').exists() else f'/{pre}/*  /{pre}/index.html  404',
               f'/  {NIEUW}/{pre}/  301!',
               f'/*  {NIEUW}/{pre}/:splat  301']
    (uit / '_redirects').write_text('\n'.join(regels) + '\n', encoding='utf-8')
    hdr = regels_prefix(oude_headers, pre) if oude_headers.strip() else ''
    hdr += '\n/sw.js\n  Cache-Control: no-cache\n'
    (uit / '_headers').write_text(hdr, encoding='utf-8')
    print(f'submap {pre}: {n} bestanden herschreven, alles staat onder /{pre}/')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], [h for h, s in VERHUISD.items() if s == sys.argv[3]])
