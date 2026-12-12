"""Interne links naar pagina's met noindex krijgen rel="nofollow".

Google zag ruim 3.400 pagina's wel ("gevonden") maar indexeerde ze niet: vooral merkproducten (/product/...) en dunne
vergelijkingen die we zelf al op noindex hadden gezet. Door de interne links ernaar nofollow te maken, besteedt Google zijn
crawltijd aan de pagina's die wél in Google horen. Voor bezoekers verandert er niets.

  python3 scripts/nofollow_noindex.py public
"""
import os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "public"
NOINDEX = re.compile(r'<meta name="robots" content="[^"]*noindex')

paden = {}
for d, _, fs in os.walk(ROOT):
    if "index.html" in fs:
        p = os.path.join(d, "index.html")
        url = "/" + os.path.relpath(d, ROOT).replace(os.sep, "/") + "/"
        if url == "/./": url = "/"
        paden[url] = p
geen = set()
for url, p in paden.items():
    with open(p, encoding="utf-8") as f:
        if NOINDEX.search(f.read(8000)): geen.add(url)

A = re.compile(r'<a\b([^>]*?)\bhref="(/[^"#?]*)"([^>]*)>')
def vervang(m):
    voor, href, na = m.groups()
    if href not in geen or "rel=" in voor + na: return m.group(0)
    return f'<a{voor}href="{href}" rel="nofollow"{na}>'

n_pag = n_link = 0
for url, p in paden.items():
    with open(p, encoding="utf-8") as f: h = f.read()
    nieuw, k = A.subn(lambda m: vervang(m), h)
    k = sum(1 for _ in re.finditer(r'rel="nofollow"', nieuw)) - sum(1 for _ in re.finditer(r'rel="nofollow"', h))
    if k:
        with open(p, "w", encoding="utf-8") as f: f.write(nieuw)
        n_pag += 1; n_link += k
print(f"nofollow: {len(geen)} noindex-pagina's, {n_link} links in {n_pag} pagina's")
