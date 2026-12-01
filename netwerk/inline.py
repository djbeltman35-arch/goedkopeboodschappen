#!/usr/bin/env python3
"""Laatste stap van de build: netwerk.css (± 0,7 KB) direct in de pagina zetten.

Een los stijlbestand blokkeert het tekenen van de pagina tot het binnen is (Lighthouse 'render-blocking', ± 0,3 s op mobiel).
Zo klein is sneller als <style> in de pagina. De CSP staat 'unsafe-inline' voor stijlen toe.
    python3 netwerk/inline.py public
"""
import pathlib, re, sys

BESTANDEN = ['/netwerk.css']


def main(map_):
    root = pathlib.Path(map_)
    css = {}
    for b in BESTANDEN:
        f = root / b.lstrip('/')
        if f.exists() and f.stat().st_size < 12000:
            css[b] = f.read_text(encoding='utf-8').strip()
    n = 0
    for p in root.rglob('*.html'):
        t = p.read_text(encoding='utf-8', errors='ignore'); t0 = t
        for b, inhoud in css.items():
            t = re.sub(r'<link rel="stylesheet" href="' + re.escape(b) + r'(\?[^"]*)?"\s*/?>', lambda m: '<style>' + inhoud + '</style>', t, count=1)
        if t != t0:
            p.write_text(t, encoding='utf-8'); n += 1
    print(f"inline: {len(css)} stijlbestand(en) direct in {n} pagina's gezet")


if __name__ == '__main__':
    main(sys.argv[1])
