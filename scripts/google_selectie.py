"""Houdt de zwakke pagina's uit Google en laat alleen de sterke erin (sinds 27 december 2026).

Waarom: eind oktober 2026 viel boodschappenvergelijk.nl in Google in twee dagen van 1.683 naar 30 vertoningen, terwijl ruim
2.100 pagina's geïndexeerd bleven. Vermoeden: te veel gelijksoortige pagina's op een jong domein. Daarom ~500 sterke pagina's.

Wat er gebeurt:
- Alles blijft bestaan en werkt voor bezoekers. Zwakke pagina's krijgen alleen <meta name="googlebot" content="noindex">.
  Bewust "googlebot" en niet "robots": Bing, DuckDuckGo en ChatGPT-zoeken mogen ze wel blijven tonen.
- sitemap.xml bevat alleen de sterke pagina's; de rest staat in sitemap-overig.xml. Die staat in robots.txt, zodat Google
  de noindex snel ziet en Bing alles blijft vinden. Blokkeer deze pagina's NIET in robots.txt: dan ziet Google de noindex niet.
- Draait na nofollow_noindex.py: links naar deze pagina's blijven gewone links, anders bezoekt Google ze te weinig.

Een pagina toch in Google? Zet haar in data/google-selectie.json. Nieuwe product-, maaltijd- en plaatspagina's staan
standaard uit; andere nieuwe pagina's (uitleg, thema's) staan standaard aan. Terugdraaien: haal de regel uit build.sh.

  python3 scripts/google_selectie.py public
"""
import collections, json, os, re, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "public"
BASE = "https://boodschappenvergelijk.nl"
HIER = os.path.dirname(os.path.abspath(__file__))
KEUZE = json.load(open(os.path.join(HIER, "..", "data", "google-selectie.json"), encoding="utf-8"))
LIJST = {k: set(KEUZE[k]) for k in ("vergelijk", "maaltijden", "vergelijk-supermarkten")}
NOOIT = {"product", "goedkoopste-supermarkt-in", "merkproducten"}  # losse pagina's; de overzichtspagina zelf blijft in Google

def in_google(pad):
    deel, _, rest = pad.strip("/").partition("/")
    if not rest: return True
    if deel in NOOIT: return False
    return deel not in LIJST or rest in LIJST[deel]

sm = os.path.join(OUT, "sitemap.xml")
xml = open(sm, encoding="utf-8").read()
kop = xml[:xml.index("  <url>")]
sterk, overig = [], []
for blok in re.findall(r"  <url>.*?</url>\n", xml, flags=re.S):
    pad = re.search(r"<loc>([^<]+)</loc>", blok).group(1)[len(BASE):]
    (sterk if in_google(pad) else overig).append((pad, blok))
if not 300 <= len(sterk) <= 900:
    sys.exit(f"google_selectie: {len(sterk)} pagina's voor Google, dat klopt niet")

for pad, _ in overig:
    p = os.path.join(OUT, pad.strip("/"), "index.html")
    h = open(p, encoding="utf-8").read()
    n = re.sub(r'(<meta name="robots" content="[^"]*">)', r'\1<meta name="googlebot" content="noindex,follow">', h, count=1)
    if n == h: sys.exit(f"google_selectie: geen robots-tag in {pad}")
    open(p, "w", encoding="utf-8").write(n)

for naam, rij in (("sitemap.xml", sterk), ("sitemap-overig.xml", overig)):
    open(os.path.join(OUT, naam), "w", encoding="utf-8").write(kop + "".join(b for _, b in rij) + "</urlset>\n")
with open(os.path.join(OUT, "robots.txt"), "a", encoding="utf-8") as f:
    f.write(f"\nSitemap: {BASE}/sitemap-overig.xml\n")
print(f"google_selectie: {len(sterk)} in Google, {len(overig)} niet;",
      dict(collections.Counter(p.strip("/").split("/")[0] for p, _ in sterk if p.strip("/").count("/")).most_common()))
