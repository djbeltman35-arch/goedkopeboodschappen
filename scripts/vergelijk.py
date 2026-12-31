"""Gedeeld rekenwerk voor de paginabouwer en de prijsgeschiedenis. Was: bouwt alle pagina's van Boodschappenvergelijk in één map (standaard public/).

Gebruik: python3 scripts/bouw_paginas.py <uitmap>
Leest: <uitmap>/producten.json (Checkjebon + eigen data), data/aldi.json, data/aanbiedingen.json, data/status.json,
       scripts/cats.json en site/index.html (de app).
Maakt: startpagina, productvergelijkingen, categorieën, aanbiedingen (alle en per winkel), supermarktpagina's,
       onderlinge vergelijkingen (AH of Jumbo?), goedkoopste supermarkt, over, privacy, sitemap en robots.txt.
"""
import json, re, os, sys, html, unicodedata, datetime, itertools, statistics
from urllib.parse import quote_plus, quote
from zoneinfo import ZoneInfo

BASE = "https://boodschappenvergelijk.nl"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "public")
NU = datetime.datetime.now(ZoneInfo("Europe/Amsterdam"))
VANDAAG = NU.date().isoformat()
VERSIE = NU.strftime("%d-%m-%Y %H:%M")
MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"]
MAAND = f"{MAANDEN[NU.month - 1]} {NU.year}"
DAG = ["ma", "di", "wo", "do", "vr", "za", "zo"]
MND = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]
def kortdag(t):
    d = datetime.date.fromisoformat(t); return f"{DAG[d.weekday()]} {d.day} {MND[d.month - 1]}"
DATUM = f"{NU.day} {MAANDEN[NU.month - 1]} {NU.year}"

NAMEN = {"ah": "Albert Heijn", "jumbo": "Jumbo", "lidl": "Lidl", "aldi": "Aldi", "plus": "PLUS", "dirk": "Dirk",
         "hoogvliet": "Hoogvliet", "dekamarkt": "DekaMarkt", "vomar": "Vomar", "spar": "SPAR", "poiesz": "Poiesz", "ekoplaza": "Ekoplaza", "nettorama": "Nettorama"}
KORT = {"ah": "AH"}
esc = lambda s: html.escape(str(s if s is not None else ""), quote=True)
eur = lambda v: ("€ %.2f" % v).replace(".", ",")
def tag(v, cls=""):
    return f'<span class="tag {cls}"><span class="e">€</span>{("%.2f" % v).replace(".", ",")}</span>'
def slug(t):
    t = unicodedata.normalize("NFD", t.lower()); t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")
def norm(s):
    s = unicodedata.normalize("NFD", str(s).lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9,.]+", " ", s); s = re.sub(r",(?!\d)", " ", s); s = re.sub(r"(\d)[,.](\d)", r"\1,\2", s); return s.split()
def eenheid(u): return {"kg": "kilo", "l": "liter", "st": "stuk"}.get(u, "")
def per(v, u): return f"{eur(v)} per {eenheid(u)}" if v is not None and u else ""
# Nederlandse ij is één letter: "ijsthee" wordt "IJsthee" (niet "Ijsthee").
cap = lambda t: ("IJ" + t[2:]) if t[:2] == "ij" else t[:1].upper() + t[1:]

# ---------- data ----------
d = json.load(open(os.path.join(OUT, "producten.json")))
stores, prods = d["stores"], d["products"]
aldi_pad = os.path.join(ROOT, "data", "aldi.json")
if os.path.exists(aldi_pad) and not os.environ.get("ZONDER_ALDI"):
    ai = len(stores); stores.append({"id": "aldi", "name": "Aldi", "base": ""})
    for r in json.load(open(aldi_pad)).get("products", []): prods.append([ai, *r])
SIDX = {s["id"]: i for i, s in enumerate(stores)}
for s in stores: s["count"] = 0
for p in prods: stores[p[0]]["count"] += 1
ACTIEF = [s["id"] for s in stores if s["count"]]
AANTAL = len(ACTIEF)

SEARCHL = {"lidl": lambda n: "https://www.lidl.nl/q/search?q=" + quote_plus(re.sub(r"\s*\(Lidl-kassabon[^)]*\)", "", n)), "dekamarkt": lambda n: "https://www.dekamarkt.nl/zoeken?zoekterm=" + quote_plus(n)}
def plink(p):
    s = stores[p[0]]
    if str(p[2]).startswith("http"): return p[2]
    return SEARCHL[s["id"]](p[1]) if s["id"] in SEARCHL else s["base"] + p[2]

off_pad = os.path.join(ROOT, "data", "aanbiedingen.json")
if os.environ.get("ZONDER_AANBIEDINGEN"): off_pad = "/nonexistent"
OFFERS = []
if os.path.exists(off_pad):
    od = json.load(open(off_pad))
    OFFERS = [o for o in od.get("offers", []) if o.get("p") and o.get("s") in NAMEN and (not o.get("t") or o["t"] >= VANDAAG)]
    OFF_UPDATED = od.get("updated")
NU_GELDIG = [o for o in OFFERS if not o.get("v") or o["v"] <= VANDAAG]
# Winkels waarvan we alleen de aanbiedingen hebben (Lidl, zolang de gewone prijzen niet actueel zijn) tellen ook mee.
AANTAL = len(set(ACTIEF) | {o["s"] for o in NU_GELDIG if o.get("s") in NAMEN})
for o in OFFERS:
    o["pct"] = (o["was"] - o["p"]) / o["was"] if o.get("was") and o["was"] > o["p"] else 0
    o["hay"] = set(norm(o["n"] + " " + (o.get("sz") or "")))

# Aanbieding koppelen aan product (zelfde logica als de app)
def pkey(p):
    sid, l = stores[p[0]]["id"], str(p[2])
    if sid == "ah": m = re.search(r"wi(\d+)", l); return "wi" + m.group(1) if m else None
    if sid == "jumbo": m = re.search(r"(\d+[A-Z]{2,4})/?$", l); return m.group(1) if m else None
    if sid == "plus": m = re.search(r"-(\d+)/?$", l); return m.group(1) if m else None
    if sid == "hoogvliet": return re.sub(r"-\d+$", "", re.sub(r"^.*/product/", "", l).rstrip("/"))
    if sid in ("dirk", "dekamarkt", "poiesz"): m = re.search(r"(\d+)/?$", l); return m.group(1) if m else None
    return None
OKEY = {(o["s"], o["k"]): o for o in NU_GELDIG if o.get("k")}
def offer_of(p):
    k = pkey(p); o = OKEY.get((stores[p[0]]["id"], k)) if k else None
    return o if o and o["p"] < p[3] - .004 else None
def stuks_nodig(o):
    """Actieprijs die pas geldt bij meer stuks ("4 voor 5,99", "1+1 gratis"): hoeveel moet je er kopen? 0 = geldt ook los. Zelfde regel als stuksNodig in site/index.html."""
    l = (o.get("lbl") or "").lower(); n = 0
    if m := re.search(r"(\d+)\s*\+\s*(\d+)\s*gratis", l):
        n = int(m[1]) + int(m[2])
        if re.search(rf"\b{n}\s*(x|-?pack|stuks)", o["n"] + " " + (o.get("sz") or ""), re.I): n = 0
    elif re.search(r"2e\s+halve\s+prijs", l): n = 2
    elif m := re.search(r"(\d+)\s+(?:([a-z]+)\s+){0,2}voor\s+€?\s*(\d+(?:[.,]\d+)?)", l):
        if int(m[1]) and not re.fullmatch(r"gram|gr|g|kilo|kg|liter|l|ml", m[2] or "") and abs(float(m[3].replace(",", ".")) / int(m[1]) - o["p"]) < .02: n = int(m[1])
    elif m := re.search(r"\bbij (\d+) (?:stuks|kratten)", l): n = int(m[1])
    return n if 1 < n <= 12 else 0
def eff(p):
    o = offer_of(p); return o["p"] if o else p[3]
def eff_unit(p):
    return p[5] * eff(p) / p[3] if p[5] is not None and p[3] else None

# ---------- zoeken (gelijk aan de app) ----------
ENDS = ["croissant","toetje","broodje","broodjes","flap","taart","koek","koeken","reep","repen","snack","snacks","mousse","tengels","wafels","wafel","chips","saus","drank","drink","tea","baguette","pizza","katreepjes","koekjes","salade","slaatje","hoef","loempia","servetten","carree","reiniger","muffin","muffins","kaas","mosterd","dip","spread","yoghurt"]
STARTS = ["kat", "hond"]
EXCL = set("soes soesjes soezen schijfjes fusilli kroket kroketten broodje breekbrood kaasschaaf vogelpindakaas vogelvoer vetbollen biscuit biscuits speltbiscuit seitan choco chocolade gekookte spinazie roasted americanos krieltjes salade saus smaak snack snacks reep koek koekjes chips drink mix aardbei vanille banaan zuigtabletten tabletten pastilles snoepjes gummies siroop limonade thee vla yoghurt ijs sorbet shampoo douchegel zeep geurkaars kaars luchtverfrisser wasmiddel rijstwafels wafels koeken speculaaskoeken bladerdeeg kaastengels kaasstengels tengels tapenade croissant broodjes pizzabroodjes bakmix thuisbakmix mueslireep repen rooibos kat katten kattenmousse kattenvoer hond hondenvoer pate servet design cola toetje toetjes vochtig vochtige dessert pudding cake taart soep spread dip crackers biscuit ontbijtkoek drinkyoghurt ijsthee bonbons bonen vega vegan vegetarisch rulstukjes hema muesli zonnebloem granola sheba felix whiskas gourmet sauce ajax lactosevrij lactosevrije lactose biologisch biologische bio houdbaar houdbare spaghetti macaroni penne pasta noedels mayonaise gevulde bakbananen bakbanaan glutenvrij proteine protein light zero suikervrij display bitterbal bitterballen sandwich sandwiches onigiri fuet".split())
# "ca." telt ook als maat-woord (1 kg (ca. 5 stuks)), zelfde lijst als in de app.
UNITW = set("g gr gram kg kilo l liter ml cl st stuk stuks per x ca ca. pak pack fles blik zak naturel inhoud".split())
# AH-maaltijdsalades heten "AH Oude kaas L", "AH Kip Caesar M", "AH Tonijn S" (maat S/M/L, in gram): dat is een salade, geen kaas, kip of tonijn.
# Daarom telt "maaltijdsalade" als extra woord. Zelfde regel als SALADE_SML in site/index.html.
SALADE_SML = re.compile(r"^AH .+ [SML]$")
def _salade_sml(p): return bool(SALADE_SML.match(str(p[1]).strip())) and bool(re.search(r"\d\s*(g|gr|gram)\b", str(p[4] or "").lower()))
for p in prods:
    # "(aanbieding t/m 06-12)" achter de naam (Lidl) is geen deel van het product. Zelfde regel als in de app.
    p.append(norm(re.sub(r"\s*\(aanbieding[^)]*\)", "", p[1], flags=re.I) + " " + (p[4] or "") + (" maaltijdsalade" if _salade_sml(p) else "")))  # p[7] = woorden
def words(p): return sum(1 for x in p[7] if not re.match(r"^[\d,.%+]+[a-z]*$", x) and x not in UNITW)
# "Original taste" is gewoon de standaardversie (Coca-Cola Original taste): bij de keuze binnen een winkel telt dat als één woord. Zelfde regel als in de app.
def orig_taste(p): return 1 if "original taste" in " ".join(p[7]) else 0
# Huismerken met een naam van meer woorden (De Zaanse Hoeve Halfvolle melk bij AH, 1 de Beste Basmatirijst bij Dirk): bij de keuze binnen een winkel telt de merknaam als één woord,
# net als "AH" of "Zuivelmeester". Anders valt de goedkopere huismerkversie weg tegen een korter A-merk. Zelfde regel als in site/index.html.
HUIS_LANG = ("1 de beste", "daily chef", "de zaanse hoeve")
def huis_extra(p):
    # Niet voor diepvries of kant-en-klare maaltijden (1 de Beste Sperziebonen diepvries, Daily Chef Pita shoarma): dat is een ander product.
    n = str(p[1]).lower()
    if re.search(r"diepvries|maaltijd", str(p[2]).lower()): return 0
    h = next((h for h in HUIS_LANG if n.startswith(h + " ")), None)
    return sum(1 for x in h.split() if not re.match(r"^[\d,.%+]+[a-z]*$", x)) - 1 if h else 0
# Woordindex: per woord de producten waarin het voorkomt (veel sneller dan alle 100.000 producten langslopen).
WOORDINDEX = {}
for _i, _p in enumerate(prods):
    for _x in set(_p[7]): WOORDINDEX.setdefault(_x, []).append(_i)
_VOCAB = list(WOORDINDEX)
_VREEMD = {}
# Woorden van 4 letters die als eind van een samengesteld woord hetzelfde soort product blijven; meervoud -elen telt ook als -els. Zelfde als in de app.
SAMEN4 = {"soep", "gold"}
def samen_ok(w): return len(w) >= 5 or w in SAMEN4
def els_alt(w): return w[:-2] + "s" if len(w) >= 6 and w.endswith("elen") else None
# En andersom: -els telt ook als -elen (sinaasappels = perssinaasappelen); als eind van een samengesteld woord pas vanaf 8 letters
# (appels ≠ aardappelen). Zelfde regel als elenAlt in site/index.html.
def elen_alt(w): return w[:-1] + "en" if len(w) >= 6 and w.endswith("els") else None
BIO = {"bio", "biologisch", "biologische"}
def _vreemd_woord(x, t):
    k = (x, t)
    if k not in _VREEMD:
        _VREEMD[k] = x not in t and (x in EXCL or not any(samen_ok(w) and x.endswith(w) for w in t) and (any(x.endswith(e) and x != e.rstrip("s") for e in ENDS) or any(x.startswith(e) for e in STARTS)))
    return _VREEMD[k]
VERFIJN = {k: v for k, v in json.load(open(os.path.join(ROOT, "scripts", "verfijn.json"))).items() if not k.startswith("_")}
def _verfijn(m, t):
    niet = [n for n in VERFIJN.get(" ".join(t), []) if not any(n in w for w in t)]
    return [p for p in m if not any(n in x for x in p[7] for n in niet)] if niet else m

# ---------- verpakking: blik of fles, inhoud per stuk en aantal (zelfde logica als pakInfo in de app) ----------
_MAAT = {"ml": 1, "milliliter": 1, "cl": 10, "l": 1000, "liter": 1000, "ltr": 1000, "g": 1, "gr": 1, "gram": 1, "kg": 1000, "kilo": 1000}
_MAATRE = r"(\d+(?:\.\d+)?)\s*(ml|milliliter|cl|ltr|liter|l|gram|gr|g|kg|kilo)\b"
_DRANK = {"fris", "water", "bier", "wijn"}
# Totale inhoud zonder aantal: welke verpakking is het meestal? (per soort drank)
_TOT = {"fris": {1800: (12, 150), 3960: (12, 330), 7920: (24, 330), 5000: (20, 250), 6000: (4, 1500), 9000: (6, 1500), 3000: (2, 1500)},
        "water": {9000: (6, 1500), 3000: (6, 500), 6000: (4, 1500), 4500: (3, 1500)},
        "bier": {7200: (24, 300), 6000: (24, 250), 7920: (24, 330), 12000: (24, 500), 1800: (6, 300), 1980: (6, 330), 3000: (6, 500),
                 3960: (12, 330), 3600: (12, 300), 2000: (4, 500), 2640: (6, 440), 1500: (6, 250), 1320: (4, 330), 4260: (12, 355)}}
def pakinfo(naam, eenh, soort):
    """Geeft (pak, ml per stuk, aantal) of None als de verpakking niet te bepalen is."""
    n_ = str(naam or "").lower().replace(",", "."); u_ = str(eenh or "").lower().replace(",", ".")
    s = n_ + " | " + u_
    m = re.search(r"(?:(\d+)\s*x\s*)?(\d+)\s*x\s*" + _MAATRE, s)
    if m:
        n = int(m.group(2)) * (int(m.group(1)) if m.group(1) else 1); ml = float(m.group(3)) * _MAAT[m.group(4)]
    else:
        c = re.search(r"\b(\d+)\s*[- ]?\s*(pack|pak|fles|flessen|flesjes|blikken|blikjes|st\.?|stuks)\b", n_)
        n = int(c.group(1)) if c else None
        mm = re.search(_MAATRE, u_) or re.search(_MAATRE, n_)
        if not mm:
            st = re.search(r"\b(\d+)\s*(st\.?|stuks|stuk|rollen|rol|pads|cups|capsules|zakjes|tabletten|wasbeurten|scoops|eieren)\b", u_ + " " + n_)
            return ("", 0, int(st.group(1))) if st else None
        ml = float(mm.group(1)) * _MAAT[mm.group(2)]
        if soort not in _DRANK: n = n or 1
        elif n and n > 1:
            if ml >= 900 and ml / n >= 150: ml = ml / n
        else:
            t = _TOT.get(soort, {}).get(round(ml))
            if t: n, ml = t
            elif ml > 2000 or re.search(r"\b(krat|tray|multipack|sixpack|voordeelpack)\b", n_): return None
            else: n = n or 1
    ml = round(ml)
    if soort not in _DRANK: pak = ""
    elif re.search(r"\b(blik|blikje|blikjes|blikken|can|cans)\b", n_): pak = "blik"
    elif re.search(r"\b(fles|flesje|flesjes|flessen|beugel|draaidop|twist|mono|bottle)\b", n_) or (soort == "bier" and "krat" in n_): pak = "fles"
    elif re.search(r"\b(pak|wijntap|tap|box|bag)\b", n_): pak = "pak"
    elif soort == "fris": pak = "blik" if ml <= 355 else "fles"
    elif soort == "bier": pak = "blik" if ml in (330, 355, 440, 500, 568) else "fles"
    elif soort == "wijn": pak = "fles" if ml <= 1000 else "pak"
    else: pak = "fles"
    return pak, ml, n
def is_alcoholvrij(naam):
    return bool(re.search(r"\b0[.,]0\b|alcoholvrij|alkoholfrei|alcohol ?free|\bmalt\b", str(naam).lower()))
LITERS = {}  # liters per verpakking, voor varianten: dan vergelijken we altijd per liter
VARIANT = json.load(open(os.path.join(ROOT, "scripts", "varianten.json")))
VARNORM = {" ".join(norm(k)): v for k, v in VARIANT.items()}
class Treffers(list):
    paar = frozenset()
    ref = None  # ook de producten met het zoekwoord na "in": tellen mee voor de gewone prijs per kilo/liter, maar worden niet gekozen
    bio = ()  # bio-versies bij winkels die ook een gewone versie hebben
def _variant(v):
    seen, uit = set(), Treffers()
    uit.paar = set()
    for z in v["zoek"]:
        mz = matches(z, basis=True)
        for p in mz:
            if id(p) in seen: continue
            seen.add(id(p)); w = p[7]
            if id(p) in mz.paar: uit.paar.add(id(p))
            if any(x == n or (len(n) >= 4 and n in x) for x in w for n in v["niet"]): continue
            if v.get("wel") and not any(x == n or (len(n) >= 4 and n in x) for x in w for n in v["wel"]): continue
            if v.get("alc") == "vrij" and not is_alcoholvrij(p[1]): continue
            if v.get("alc") == "met" and is_alcoholvrij(p[1]): continue
            if v.get("ml") or v.get("n") or v.get("pak"):
                info = pakinfo(p[1], p[4], v.get("soort"))
                if not info: continue
                pak, ml, n = info
                if v.get("pak") and pak != v["pak"]: continue
                if v.get("ml") and not v["ml"][0] <= ml <= v["ml"][1]: continue
                if v.get("n") and not v["n"][0] <= n <= v["n"][1]: continue
                if v.get("soort") in _DRANK: LITERS[id(p)] = ml * n / 1000
            uit.append(p)
    return uit
def _erin(h, t, paren):
    # Zoekwoord staat pas na "in" (tonijn in zonnebloemolie, bonen in tomatensaus): dan is het de saus of olie waar iets anders in zit. Zelfde regel als erin() in site/index.html.
    hit = lambda x: x in paren or any(x == w or (samen_ok(w) and x.endswith(w)) for w in t)
    i = next((k for k, x in enumerate(h) if hit(x)), -1)
    return i >= 2 and h[i - 1] == "in"
def matches(term, basis=False):
    t = tuple(norm(term))
    if not t: return Treffers()
    if not basis and " ".join(t) in VARNORM: return _variant(VARNORM[" ".join(t)])
    sets = []
    for w in t:
        # Een woord past als heel woord of als eind van een samengesteld woord (scharreleieren, roomboter).
        ids = set()
        for x in ([w, w + "."] if not samen_ok(w) else [x for x in _VOCAB if x.endswith(w)] + [w + "."]):
            ids.update(WOORDINDEX.get(x, ()))
        if els_alt(w):
            for x in _VOCAB:
                if x.endswith(els_alt(w)): ids.update(WOORDINDEX[x])
        if elen_alt(w):
            for x in ([x for x in _VOCAB if x.endswith(elen_alt(w))] if len(w) >= 8 else [elen_alt(w)]):
                ids.update(WOORDINDEX.get(x, ()))
        sets.append(ids)
    # Twee zoekwoorden die in de productnaam aan elkaar staan tellen ook (vanille vla = vanillevla). Zelfde regel als in site/index.html.
    paren = tuple(t[i] + t[i + 1] for i in range(len(t) - 1))
    los = [set(x) for x in sets]
    for i, pr in enumerate(paren):
        ids = set(WOORDINDEX.get(pr, ()))
        # Een bijvoeglijk naamwoord dat zo aan elkaar staat telt met of zonder -e (lactose vrije melk = lactosevrij melk). Zelfde regel als in de app.
        if i < len(paren) - 1 and len(pr) >= 5: ids |= set(WOORDINDEX.get(pr[:-1] if pr.endswith("e") else pr + "e", ()))
        sets[i] |= ids; sets[i + 1] |= ids
    # Een samengesteld zoekwoord dat in de productnaam als twee losse woorden staat telt ook (pitabroodjes = pita broodjes). Zelfde regel als in de app.
    delen = []
    for k, w in enumerate(t):
        if len(w) < 7: continue
        for i in range(3, len(w) - 2):
            a, b = w[:i], w[i:]
            if a not in WOORDINDEX or b not in WOORDINDEX: continue
            for j in set(WOORDINDEX[a]) & set(WOORDINDEX[b]):
                h = prods[j][7]
                if any(h[q] == a and h[q + 1] == b for q in range(len(h) - 1)):
                    sets[k].add(j); los[k].add(j); delen += [a, b]
    m = [prods[i] for i in sorted(set.intersection(*sets))]
    # Een zoekwoord met of zonder -e is geen ander product (biologisch/biologische, houdbaar/houdbare).
    tv = t + tuple(a for a in map(els_alt, t) if a) + tuple(a for a in map(elen_alt, t) if a) + paren + tuple(delen) + tuple(w[:-1] if w.endswith("e") else w + "e" for w in t + paren[:-1] if len(w) >= 5)
    clean0 = [p for p in m if not any(_vreemd_woord(x, tv) for x in p[7])]
    clean1 = [p for p in clean0 if not _erin(p[7], t, paren)]
    # Heeft een winkel het alleen biologisch (Dirk: Bio+ lijnzaad gebroken), dan telt de bio-versie voor die winkel toch mee. Zelfde regel als in site/index.html.
    # Wat de uitsluitwoorden van de zoekterm (verfijn.json) weghalen telt niet als gewone versie (AH: alleen stemgember, verse gember alleen biologisch). Zelfde als in de app.
    heeft = {p[0] for p in _verfijn(clean1, t)}
    bio_alt = [p for p in m if p[0] not in heeft and any(x in BIO and x not in tv for x in p[7])
               and not any(x not in BIO and _vreemd_woord(x, tv) for x in p[7]) and not _erin(p[7], t, paren)] if clean1 else []
    clean = clean1 + bio_alt
    r = Treffers(_verfijn(clean or m, t))
    if clean1 and len(clean1) < len(clean0): r.ref = _verfijn(clean0 + bio_alt, t)
    # De bio-versie bij winkels die ook een gewone versie hebben: gaat alleen voor als die goedkoper is (zie per_store).
    if clean1: r.bio = _verfijn([p for p in m if p[0] in heeft and any(x in BIO and x not in tv for x in p[7])
                                 and not any(x not in BIO and _vreemd_woord(x, tv) for x in p[7]) and not _erin(p[7], t, paren)], t)
    # Alleen via aan elkaar geschreven woorden gevonden: telt als het aantal losse woorden (vanillevla = vanille vla). Zelfde regel als in de app.
    if paren: r.paar = {id(prods[i]) for i in set.intersection(*sets) - set.intersection(*los)}
    return r
SLECHT = {}  # per zoekterm: producten waarvan de prijs per eenheid niet te vergelijken is (andere eenheid of foute maat)
GERED = {}   # per zoekterm: producten die de mediaan over alle eenheden samen afkeurde, maar in de gewone eenheid gewoon kloppen
def per_store(m, t=None):
    if not m: return {}
    paar = getattr(m, "paar", ())
    def words(p, _w=globals()["words"]): return _w(p) + (1 if id(p) in paar else 0)
    full = getattr(m, "ref", None) or m
    los = [p for p in full if id(p) not in paar] or full
    # Producten die alleen via aan elkaar geschreven woorden passen bepalen niet de gewone prijs per kilo/liter.
    bad = mark_bad(full, los)
    gmin = min(words(p) for p in los); by = {}
    for p in m:
        # Lange huismerknaam: telt ook mee als de naam zonder dat merk niet langer is dan de kortste treffer (De Zaanse Hoeve Halfvolle melk).
        if words(p) > gmin + 2 and not (huis_extra(p) and words(p) - huis_extra(p) - 1 <= gmin): continue
        by.setdefault(p[0], []).append(p)
    cand = [p for p in full if words(p) <= gmin + 2]
    ok = redden(cand, gmin, bad, words, [p for p in cand if id(p) not in paar] or cand)
    slecht = bad - ok
    if t is not None: SLECHT[t], GERED[t] = slecht, ok
    def key(p):
        if id(p) in slecht: return 1e6 + eff(p)
        u = vgl_unit(p)
        return u if u is not None else eff(p) * 1000
    res, kand = {}, {}
    for si, arr in by.items():
        mn = min(words(p) for p in arr)
        kand[si] = sorted([p for p in arr if words(p) - orig_taste(p) - huis_extra(p) <= mn + 1], key=key)
        res[si] = kand[si][0]
    # Is de bio-versie bij die winkel goedkoper per kilo/liter/stuk dan de gewone (Vomar: Bio+ gebroken lijnzaad), dan gaat die voor.
    # Alleen met dezelfde eenheid, een even korte naam (plus het woord bio) en hooguit de helft goedkoper (anders klopt de maat niet). Zelfde regel als in site/index.html.
    # Heeft een winkel geen gewone versie met een korte naam (AH: alleen gember in sap of thee), dan telt de bio-versie (AH Biologisch Gember). Zelfde regel als in de app.
    geen = {}
    for p in getattr(m, "bio", ()):
        if p[0] in res or words(p) > gmin + 2: continue
        if p[0] not in geen or key(p) < key(geen[p[0]]): geen[p[0]] = p
    for si, p in geen.items(): res[si] = p; kand[si] = [p]
    for p in getattr(m, "bio", ()):
        q = res.get(p[0])
        if q is None or id(q) in slecht or words(p) > words(q) + 1: continue
        u, uq = vgl_unit(p), vgl_unit(q)
        # Gewone versie zonder bekende inhoud (TastyBasics brood lijnzaad bij Jumbo): de bio-versie met inhoud is beter te vergelijken.
        if u is not None and uq is None and vgl_eh(p) in ("kg", "l"): res[p[0]] = q = p; continue
        if vgl_eh(p) == vgl_eh(q) and u is not None and uq is not None and uq / 2 <= u < uq: res[p[0]] = p
    # Prijs per stuk (of onbekende inhoud) is niet te vergelijken met prijs per kilo/liter: tellen de meeste winkels per kilo/liter, dan gaat die niet voor.
    v = [p for p in res.values() if id(p) not in slecht]
    gw = lambda p: vgl_unit(p) is not None and vgl_eh(p) in ("kg", "l")
    n_g = sum(1 for p in v if gw(p))
    if n_g >= 3 and n_g > len(v) - n_g:
        # Heeft die winkel ook een versie met prijs per kilo/liter (Dirk: Kiwi green verpakt 1 kg), dan telt die. Zelfde als in de app.
        # Alleen in dezelfde eenheid als de meeste winkels (kiwi per kilo, geen kiwi-water per liter).
        dom = "kg" if 2 * sum(1 for p in v if gw(p) and vgl_eh(p) == "kg") >= n_g else "l"
        for p in v:
            if gw(p): continue
            alt = next((q for q in kand.get(p[0], ()) if q is not p and id(q) not in slecht and gw(q) and vgl_eh(q) == dom), None)
            if alt is not None: res[p[0]] = alt
            else: slecht.add(id(p))
    return dict(sorted(res.items(), key=lambda kv: key(kv[1])))
def redden(cand, gmin, bad, words=words, ref=None):
    """Afgekeurd door de mediaan over alle eenheden samen, maar het product heeft dezelfde eenheid als de meeste winkels,
    een korte naam (echt het gezochte product) en een prijs die past bij de rest in die eenheid: dan telt het gewoon mee."""
    n = {}
    for si, e in {(p[0], vgl_eh(p)) for p in cand if vgl_unit(p) is not None}: n[e] = n.get(e, 0) + 1
    if not n: return set()
    dom = max(n, key=lambda e: (n[e], {"kg": 2, "l": 1}.get(e, 0)))
    u = sorted(vgl_unit(p) for p in (cand if ref is None else ref) if vgl_unit(p) is not None and vgl_eh(p) == dom)
    if len(u) < 3: return set()
    med = u[len(u) // 2]
    return {id(p) for p in cand if id(p) in bad and vgl_eh(p) == dom and words(p) <= gmin + 1 and med / 3 <= vgl_unit(p) <= med * 3}
def vergelijkbaar(t, p): return id(p) not in SLECHT[t] if t in SLECHT else id(p) not in BAD
BAD = set()
from kcal import kcal_van
def kcal_txt(t):
    k = kcal_van(t)
    if not k: return ""
    return f"{k[0]} kcal per {k[1]}"
def kcal_pak(t, p):
    """Ongeveer aantal kcal in de hele verpakking (als we de inhoud kennen)."""
    k = kcal_van(t)
    if not k or k[1] == "kopje" or not k[0]: return None
    l = LITERS.get(id(p))
    if l: tot = l * 1000
    else:
        i = pakinfo(p[1], p[4], None)
        if not i or not i[1]: return None
        tot = i[1] * i[2]
    if tot <= 0 or tot > 25000: return None
    return round(k[0] * tot / 100 / 10) * 10
def toon_unit(p):
    """Prijs per eenheid zoals we die tonen: bij drankverpakkingen altijd per liter."""
    l = LITERS.get(id(p))
    return (eff(p) / l, "l") if l else (eff_unit(p), p[6])
def vgl_unit(p):
    l = LITERS.get(id(p))
    return eff(p) / l if l else eff_unit(p)
def vgl_eh(p): return "l" if id(p) in LITERS else p[6]
def mark_bad(arr, ref=None):
    # Een prijs per kilo of liter die ver van de rest afwijkt, komt bijna altijd door een verkeerde maat in de data.
    u = sorted(v for v in (vgl_unit(p) for p in (arr if ref is None else ref)) if v is not None)
    if len(u) < 3: return set()
    med = u[len(u) // 2]
    bad = {id(p) for p in arr if vgl_unit(p) is not None and (vgl_unit(p) > med * 3 or vgl_unit(p) < med / 3)}
    # Heel lage prijzen die bij minstens twee supermarkten ongeveer gelijk zijn, zijn echt (prijsvechters zoals rode kool,
    # appelmoes of stroopwafels voor een paar dubbeltjes), geen fout in de data.
    # Streng: bij minstens 3 supermarkten, met ongeveer dezelfde prijs per kilo én dezelfde verpakkingsgrootte (tot 1/16 van de mediaan).
    laag = [p for p in arr if id(p) in bad and med / 16 <= vgl_unit(p) < med / 3]
    hoev = lambda p: eff(p) / vgl_unit(p)
    for p in laag:
        zelfde = {q[0] for q in laag if 0.67 <= vgl_unit(q) / vgl_unit(p) <= 1.5 and 0.85 <= hoev(q) / hoev(p) <= 1.18}
        if len(zelfde) >= 3: bad.discard(id(p))
    BAD.update(bad)
    return bad
def rank(p):
    if id(p) in BAD: return 1e6 + eff(p)
    u = vgl_unit(p)
    return u if u is not None else eff(p) * 1000

CATS = json.load(open(os.path.join(ROOT, "scripts", "cats.json")))
TERMS = []
for c in CATS:
    for t in c[2]:
        if t not in TERMS: TERMS.append(t)
CATOF = {}
for c in CATS:
    for t in c[2]: CATOF.setdefault(t, c)
GROEPEN = json.load(open(os.path.join(ROOT, "scripts", "groepen.json")))
GROEPICOON = {g: i for g, i in GROEPEN}
SUBS = {g: [c for c in CATS if c[3] == g] for g, _ in GROEPEN}

# ---------- aanbiedingen indelen in dezelfde (sub)categorieën als de producten ----------
_SUBTERMEN = []  # (categorie, woorden van de zoekterm, uitsluitwoorden)
for _c in CATS:
    for _t in _c[2]:
        _k = " ".join(norm(_t))
        for _z in (VARNORM[_k]["zoek"] if _k in VARNORM else [_t]):
            _w = tuple(norm(_z))
            if _w: _SUBTERMEN.append((_c, _w, [n for n in VERFIJN.get(" ".join(_w), []) if not any(n in x for x in _w)], _t))
# Index: per woord (en per woorddeel van 5+ letters aan het eind) de zoektermen die met dat woord beginnen. Veel sneller dan alles langslopen.
_SUBIDX = {}
for _i, (_c, _w, _n, _t) in enumerate(_SUBTERMEN): _SUBIDX.setdefault(_w[0], []).append(_i)
def _kandidaten(ws):
    ids = set()
    for x in ws:
        ids.update(_SUBIDX.get(x, ()))
        for k in range(1, len(x) - 4): ids.update(_SUBIDX.get(x[k:], ()))  # samengestelde woorden: "tomatensoep" vindt "soep"
    return [_SUBTERMEN[i] for i in sorted(ids)]
def subcat_van(naam, groep):
    """Beste subcategorie voor een aanbieding: (categorie, aantal woorden, zoekterm) van de meest specifieke zoekterm die past, binnen de eigen hoofdgroep."""
    ws = set(norm(naam)); beste = None
    pas = lambda w: w in ws or (len(w) >= 5 and any(x.endswith(w) for x in ws))
    for c, tw, niet, term in _kandidaten(ws):
        if groep != "Overig" and c[3] != groep: continue
        if not all(pas(w) for w in tw) or any(n in x for x in ws for n in niet): continue
        if beste is None or len(tw) > beste[1]: beste = (c, len(tw), term)
    return beste

# Merk naar categorie, geleerd uit de producten: van een merk (eerste woord, bij minstens 3 winkels) de soort waar het meestal onder valt.
# Zo komt een aanbieding als "Ritter Sport Wit hazelnoot" bij Chocolade, ook als de naam geen soortwoord bevat.
HUISMERK_W = {"ekoplaza", "ah", "jumbo", "jumbo's", "plus", "pcd", "1", "g'woon", "gwoon", "dekavers", "dekamarkt", "hoogvliet", "spar", "poiesz", "vomar", "lidl", "aldi",
              "melkan", "zuivelmeester", "bio+", "smaakt", "daily", "derlon", "bonbébé", "bonbebe", "uit", "boerentrots", "euroshopper"}
def eerste_woord(naam):
    m = re.findall(r"[a-z0-9à-ÿ'&+-]+", str(naam).lower()); return m[0] if m else ""
def _merkkaart():
    per, win = {}, {}
    for p in prods:
        f = eerste_woord(p[1])
        if len(f) < 2 or f in HUISMERK_W or f[0].isdigit(): continue
        per.setdefault(f, []).append(p); win.setdefault(f, set()).add(p[0])
    kaart = {}
    for f, lst in per.items():
        if len(lst) < 6 or len(win[f]) < 3: continue
        tel = {}
        for p in lst[:40]:
            r = subcat_van(p[1], "Overig")
            if r: tel[r[0][0]] = tel.get(r[0][0], 0) + 1
        n = sum(tel.values())
        if n >= 5 and n / min(len(lst), 40) >= .4:  # het merk moet voor een flink deel in soorten vallen, anders liever geen keuze
            c, k = max(tel.items(), key=lambda kv: kv[1])
            if k / n >= .6: kaart[f] = next(x for x in CATS if x[0] == c)
    return kaart
MERKKAART = _merkkaart()

PICKED = {}
KERN = set()  # alle producten die bij een categorie-soort horen: de app laadt die eerst (producten-kern.json)
for t in TERMS:
    _m = matches(t); KERN.update(map(id, _m))
    rows = list(per_store(_m, t).items())
    if rows: PICKED[t] = rows
# Spellingvarianten van hetzelfde product: de variant vindt bijna niets (kippendijfilet: alleen Jumbo, noindex),
# terwijl Google er wel zoekopdrachten als "kipdijfilet" op toont. Eén pagina met alle winkels is beter:
# de variant wordt niet gebouwd en stuurt met een 301 door (zie bouw_paginas.py, DUBBEL).
# Alleen als de hoofdvorm minstens zoveel winkels heeft, anders blijft alles zoals het was.
DUBBEL = {"kippendijfilet": "kipdijfilet", "kippenvleugels": "kipvleugels",
          "curry saus": "currysaus", "kerrie saus": "kerriesaus", "kaasblokjes": "kaas blokjes"}
for _a, _b in list(DUBBEL.items()):
    if _a in PICKED and _b in PICKED and len(PICKED[_b]) >= len(PICKED[_a]): del PICKED[_a]
    else: del DUBBEL[_a]

def term_offers(t, n=6):
    w = [x for x in norm(t) if len(x) > 1]
    m = [o for o in NU_GELDIG if all(any(h == x or (len(x) >= 5 and h.endswith(x)) for h in o["hay"]) for x in w) and not any(h in EXCL and h not in w for h in o["hay"])
         and sum(1 for h in o["hay"] if not re.match(r"^[\d,.%+]+[a-z]*$", h) and h not in UNITW) <= len(w) + 3]
    niet = [x for x in VERFIJN.get(" ".join(norm(t)), []) if not any(x in y for y in w)]  # zelfde uitsluitwoorden als bij de producten
    if niet: m = [o for o in m if not any(x in h for h in o["hay"] for x in niet)]
    m.sort(key=lambda o: (o.get("pp") or o["p"] * 1000))
    return m[:n]

# ---------- basispakket: goedkoopste supermarkt ----------
# Vaste hoeveelheden, zodat elke winkel voor precies dezelfde boodschappen wordt doorgerekend.
PAKKET = [("halfvolle melk", 2, "l"), ("yoghurt", 1, "l"), ("eieren", 10, "st"), ("roomboter", .25, "kg"), ("jonge kaas", .5, "kg"),
          ("ham", .15, "kg"), ("volkoren brood", .8, "kg"), ("pindakaas", .35, "kg"), ("hagelslag", .4, "kg"), ("jam", .45, "kg"),
          ("bananen", 1, "kg"), ("appels", 1, "kg"), ("aardappelen", 2, "kg"), ("uien", 1, "kg"), ("tomaten", .5, "kg"),
          ("komkommer", 1, "st"), ("paprika", .5, "kg"), ("wortels", 1, "kg"), ("kipfilet", .5, "kg"), ("gehakt", .5, "kg"),
          ("rijst", 1, "kg"), ("spaghetti", .5, "kg"), ("pastasaus", .5, "kg"), ("olijfolie", .5, "l"), ("suiker", 1, "kg"),
          ("koffiebonen", .5, "kg"), ("thee", 20, "st"), ("sinaasappelsap", 1.5, "l"), ("cola", 1.5, "l"), ("chips", .2, "kg"),
          ("toiletpapier", 8, "st"), ("wasmiddel", 1, "l"), ("tandpasta", .075, "l"), ("afwasmiddel", .5, "l")]
# Andere eenheden waarin winkels hetzelfde verkopen (komkommer per stuk of per kilo, appels per kilo of per stuk).
OMREKEN = {"komkommer": {"kg": .4}, "appels": {"st": 6}, "uien": {"st": 8}, "bananen": {"st": 6}, "roomboter": {"st": 1},
           "thee": {"kg": .04}, "volkoren brood": {"st": 1}, "tomaten": {"st": 5}, "paprika": {"st": 3}, "eieren": {}}
# Biologische supermarkten verkopen alleen biologisch: niet eerlijk naast gewone supermarkten te zetten in de mandjes.
BIO_WINKELS = {"ekoplaza"}
def pakket_kosten(PAKKET=PAKKET, OMREKEN=OMREKEN, minimum=15, uitsluiten=BIO_WINKELS):
    tabel = {}
    for term, q, u in PAKKET:
        m = matches(term)
        rows = per_store(m, term)
        # Huismerken met een lange naam ("1 de Beste Appelmoes") vallen soms weg tegen een kort A-merk ("Hak Appelmoes").
        # Zonder de huismerknaam even kort en per kilo/liter goedkoper? Dan telt het huismerk (zelfde winkel, zelfde eenheid).
        kaal = lambda p: sum(1 for x in p[7] if not re.match(r"^[\d,.%+]+[a-z]*$", x) and x not in UNITW and x not in HUISMERK_W and x not in ("de", "beste"))
        for si, p in list(rows.items()):
            if eff_unit(p) is None or p[6] != u: continue
            alt = [x for x in m if x[0] == si and x[6] == u and vergelijkbaar(term, x) and eff_unit(x) is not None
                   and 0 < eff_unit(x) < eff_unit(p) * 0.8 and kaal(x) <= kaal(p) + 1
                   and "met" not in x[7] and not any(w in y for y in x[7] for w in ("pakket", "tortellini", "vloeibaar", "maaltijd", "stroganoff"))]
            if alt: rows[si] = min(alt, key=eff_unit)
        for si, p in rows.items():
            if not vergelijkbaar(term, p) or eff_unit(p) is None or not 0 < eff_unit(p) < 500: continue
            if p[6] == u: tabel.setdefault(term, {})[si] = (eff_unit(p) * q, p)
            elif p[6] in OMREKEN.get(term, {}): tabel.setdefault(term, {})[si] = (eff_unit(p) * OMREKEN[term][p[6]], p)
    # Eerlijk vergelijken: alleen boodschappen die bij álle meegenomen winkels te vinden zijn.
    # Winkels die te veel missen vallen af, tot er minstens 18 gemeenschappelijke boodschappen over zijn.
    winkels = [si for si, s in enumerate(stores) if s["count"] and s["id"] not in uitsluiten and sum(1 for t in tabel if si in tabel[t]) >= 0.75 * len(PAKKET)]
    while True:
        termen = [t for t, _, _ in PAKKET if t in tabel and all(si in tabel[t] for si in winkels)]
        if len(termen) >= minimum or len(winkels) <= 3: break
        winkels.remove(min(winkels, key=lambda si: sum(1 for t in tabel if si in tabel[t])))
    res = []
    for si in winkels:
        regels = [(t, tabel[t][si][0], tabel[t][si][1], False) for t in termen]
        res.append({"si": si, "tot": sum(r[1] for r in regels), "mist": 0, "regels": regels})
    res.sort(key=lambda r: r["tot"])
    return res, termen
PAK, PAKTERMEN = pakket_kosten()
if os.environ.get('DEBUG_PAKKET'):
    _t = {}
    for term, q, u in PAKKET:
        for si, p in per_store(matches(term)).items():
            ok = p[6] == u and eff_unit(p) is not None
            _t.setdefault(stores[si]['id'], []).append(term if ok else term.upper()+'('+str(p[6])+')')
    for k, v in _t.items(): print(k, len([x for x in v if x.islower()]), v)
PAKRANG = {r["si"]: i + 1 for i, r in enumerate(PAK)}
# Kerstmandje: een eenvoudig kerstdiner voor 4 personen, bij elke build bij alle supermarkten doorgerekend (zelfde regels als hierboven).
KERSTPAKKET = [("tomatensoep", 1, "l"), ("leverpastei", .1, "kg"), ("ragout", .4, "kg"), ("bladerdeeg", .45, "kg"), ("zalmfilet", .5, "kg"),
               ("kipfilet", .5, "kg"), ("krieltjes", .75, "kg"), ("appelmoes", .7, "kg"), ("roomboter", .25, "kg"), ("slagroom", .25, "l"),
               ("cava", .75, "l"), ("glühwein", 1, "l")]
KERST, KERSTTERMEN = pakket_kosten(KERSTPAKKET, {"roomboter": {"st": 1}}, minimum=10)

# Drie kant-en-klare kerstmenu's voor 4 personen (naast het kerstmandje), elk bij alle supermarkten doorgerekend.
# (slug, naam, emoji, korte omschrijving, boodschappen). Producten die niet bij alle winkels te vinden zijn, vallen vanzelf weg.
KERSTMENU_DEF = [
    ("luxe", "Luxe 3-gangenmenu", "🥂", "Gerookte zalm met rucola, varkenshaas met haricots verts en krieltjes, tiramisu en prosecco",
     [("gerookte zalm", .2, "kg"), ("rucola", .1, "kg"), ("stokbrood", .4, "kg"), ("roomboter", .25, "kg"), ("varkenshaas", .6, "kg"), ("haricots verts", .4, "kg"),
      ("krieltjes", .75, "kg"), ("champignons", .25, "kg"), ("tiramisu", .5, "kg"), ("prosecco", .75, "l")]),
    ("budget", "Budget-kerstdiner", "💶", "Tomatensoep, kipdijfilet met aardappelen, rode kool en appelmoes, vla toe",
     [("tomatensoep", 1, "l"), ("kipdijfilet", .6, "kg"), ("aardappelen", 1.5, "kg"), ("rode kool", .5, "kg"), ("appelmoes", .7, "kg"), 
      ("roomboter", .25, "kg"), ("vanillevla", 1, "l"), ("kruidenboter", .125, "kg"), ("stokbrood", .4, "kg")]),
    ("gourmet", "Gourmetpakket", "🍳", "Biefstuk, kipfilet en varkenshaas om zelf te gourmetten, met sauzen, groente, stokbrood en salade",
     [("biefstuk", .4, "kg"), ("kipfilet", .4, "kg"), ("varkenshaas", .3, "kg"), ("satesaus", .25, "kg"), ("knoflooksaus", .25, "l"), ("champignons", .25, "kg"),
      ("paprika", .5, "kg"), ("uien", .5, "kg"), ("stokbrood", .8, "kg"), ("kruidenboter", .25, "kg"), ("aardappelsalade", .5, "kg"), ("cherrytomaten", .25, "kg"), ("komkommer", 1, "st")]),
]
_KM_OM = {"stokbrood": {"st": .4}, "roomboter": {"st": 1}, "komkommer": {"kg": .4}, "paprika": {"st": 3}, "uien": {"st": 4}, "jus": {"l": .25}, "satesaus": {"l": .25}, "tiramisu": {"l": .5}}
KERSTMENUS = []
for _s, _n, _e, _o, _pk in KERSTMENU_DEF:
    try: _r, _t = pakket_kosten(_pk, _KM_OM, minimum=max(6, len(_pk) - 2))
    except Exception: continue
    if len(_r) >= 3: KERSTMENUS.append({"slug": _s, "naam": _n, "emoji": _e, "oms": _o, "res": _r, "termen": _t, "pakket": _pk})
