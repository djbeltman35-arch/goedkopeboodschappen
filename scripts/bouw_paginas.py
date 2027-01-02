"""Bouwt alle pagina's van Boodschappenvergelijk in één map (standaard public/).

Gebruik: python3 scripts/bouw_paginas.py <uitmap>
Het rekenwerk (data laden, producten zoeken, basispakket) staat in scripts/vergelijk.py.
"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vergelijk import *
from vergelijk import json, re, html, datetime, itertools, statistics, quote, quote_plus
# ---------- sjabloon ----------
FONT = ''
FAV = '<link rel="icon" href="/icons/icon.svg" type="image/svg+xml"><link rel="icon" href="/icons/icon-192.png" sizes="192x192" type="image/png"><link rel="apple-touch-icon" href="/icons/apple-touch-icon.png"><link rel="manifest" href="/manifest.webmanifest">'
GC = '<script data-goatcounter="https://goedkopeboodschappen.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
NAV = [("/nieuwsbrief/", "📬 Nieuwsbrief", "nbpil"), ("/aanbiedingen/", "Aanbiedingen", "lnk"), ("/maaltijden/", "Maaltijden", "lnk wide")]
import hoofdmenu
def _menu_winkels(): return [(w, KORT.get(w, NAMEN.get(w, w))) for w in ("ah", "jumbo", "lidl", "aldi", "plus", "dirk", "hoogvliet", "dekamarkt", "poiesz", "nettorama") if w == "nettorama" or w in ACTIEF]
def header(actief="", hier=""):
    # De link naar de pagina waar je al bent laten we weg: die staat er toch al.
    links = "".join(f'<a href="{h}"{' class="' + c + '"' if c else ""}{" aria-current=page" if h == actief else ""}{' target="_blank" rel="noopener"' if h.startswith("http") else ""}>{t}</a>' for h, t, c in NAV if h != hier)
    return f'<header class="top"><div class="wrap bar"><a class="brand" href="/" aria-label="Boodschappenvergelijk, naar de startpagina"><img src="/icons/icon.svg" alt="" width="34" height="34"><span>Boodschappenvergelijk</span></a><nav class="nav rustig drie" aria-label="Snel naar">{links}</nav>{hoofdmenu.menu(_menu_winkels())}</div></header>{hoofdmenu.MENU_JS}'
FOOTER = f'''<footer class="foot"><div class="wrap"><p class="free">Boodschappenvergelijk is gratis. Aan links met ‘Advertentie’ verdienen we iets, net als onze andere site Bespaarvriend. De volgorde in de vergelijking blijft: goedkoopste eerst.</p>
<nav aria-label="Supermarkten"><a href="/supermarkt/ah/">Albert Heijn</a><a href="/supermarkt/jumbo/">Jumbo</a><a href="/supermarkt/lidl/">Lidl</a><a href="/supermarkt/aldi/">Aldi</a><a href="/supermarkt/plus/">PLUS</a><a href="/supermarkt/dirk/">Dirk</a><a href="/supermarkt/hoogvliet/">Hoogvliet</a><a href="/supermarkt/dekamarkt/">DekaMarkt</a><a href="/supermarkt/vomar/">Vomar</a><a href="/supermarkt/spar/">SPAR</a><a href="/supermarkt/poiesz/">Poiesz</a></nav>
<nav aria-label="Over"><a href="/over/">Over deze site</a><a href="/zo-vergelijken-wij/">Zo vergelijken wij</a><a href="/ingredienten-scanner/">Ingrediëntenscanner</a><a href="/privacy/">Privacy</a><a href="/gebruiksvoorwaarden/">Gebruiksvoorwaarden</a><a href="/aanbiedingen/">Aanbiedingen</a><a href="/aanbiedingen/nettorama/">Nettorama aanbiedingen</a><a href="/nieuwsbrief/">📬 Nieuwsbrief</a><a href="/in-de-media/">In de media</a><a href="/pers/">Pers</a><a href="/goedkoopste-supermarkt-in/">Supermarkt per stad</a><a href="/maaltijden/">Complete maaltijden</a><a href="/besparen/">Besparen op boodschappen</a><a href="/dieet/">Dieet en leefstijl</a><a href="/allergie/">Allergie</a><a href="/kennisbank/">Kennisbank</a><a href="/voor-hulpverleners/">Voor budgetcoaches en hulpverleners</a><a href="/sinterklaas/">Sinterklaas</a><a href="/kerst/">Kerst</a><a href="/oud-en-nieuw/">Oud en nieuw</a><a href="/goedkoopste-supermarkt/">Goedkoopste supermarkt</a><a href="/online-boodschappen/">Online boodschappen</a><a href="/prijsindex/">Prijsindex</a><a href="/merkproducten/">Merkproducten</a><a href="/supermarkt-van-de-week/">Supermarkt van de week</a><a href="/vergelijk/">Alle producten</a><a href="/tips/">Tips en contact</a><a href="/kassabon-scannen/">Kassabon scannen</a><a href="/weekbudget/">Weekmenu binnen je budget</a><a href="/voorraad-bijhouden/">Voorraad bijhouden</a><a href="/lidl-bon/">Lidl-bon scannen</a><a href="/contact/">Contact</a></nav>
<p class="small">Gemaakt door Erik. Prijzen van de webshops van de supermarkten, bijgewerkt op {DATUM}. De prijs aan de kassa is leidend.</p><p class="small auteursrecht">© {datetime.date.today().year} Boodschappenvergelijk – Erik Beltman. Alle rechten voorbehouden. <a href="/gebruiksvoorwaarden/">Auteursrecht en gebruiksvoorwaarden</a></p></div></footer>'''
# Supermarktpagina's die vandaag niet gebouwd worden (geen producten, bijv. als het ophalen mislukt) niet in de footer
# linken: anders wijst elke pagina naar een 404.
FOOTER = re.sub(r'<a href="/supermarkt/([a-z]+)/">[^<]*</a>', lambda m: m.group(0) if m.group(1) in ACTIEF else "", FOOTER)
# Knoppen "+ Op mijn lijst" op losse pagina's: bewaren in de browser en op de startpagina aan de lijst toevoegen.
LISTJS = '''<script>(function(){const o=()=>{const h=location.hash.slice(1);if(!h)return;const d=document.getElementById(decodeURIComponent(h));if(d&&d.tagName==="DETAILS"){d.open=true;d.scrollIntoView({block:"start"})}};document.readyState==="loading"?document.addEventListener("DOMContentLoaded",o):o()})();document.addEventListener("click",e=>{const a=e.target.closest('a[href^="#"]');if(!a||a.getAttribute("href").length<2)return;const d=document.getElementById(decodeURIComponent(a.getAttribute("href").slice(1)));if(!d)return;e.preventDefault();if(d.tagName==="DETAILS")d.open=true;const g=()=>d.scrollIntoView({block:"start"});g();requestAnimationFrame(()=>{g();setTimeout(g,120);setTimeout(g,350);setTimeout(g,700)});try{history.replaceState(null,"",a.getAttribute("href"))}catch(x){}})</script><script>document.addEventListener("click",e=>{const d=e.target.closest("[data-deel]");if(!d||!navigator.share)return;e.preventDefault();try{const o=JSON.parse(d.dataset.deel);navigator.share({title:o.t,text:o.t,url:o.u}).catch(()=>{})}catch(x){}try{window.goatcounter&&goatcounter.count({path:"delen"+location.pathname,title:"Gedeeld",event:true})}catch(x){}})</script><script>(()=>{let m=null;try{m=JSON.parse(localStorage.getItem("mijn-winkel")||"null")}catch(e){}if(!m)return;document.querySelectorAll('.ptable [data-out="'+m+'"]').forEach(a=>{const r=a.closest("tr");if(!r||r.classList.contains("mijn"))return;r.classList.add("mijn");const b=document.createElement("span");b.className="mijnlbl";b.textContent="⭐ Jouw winkel";a.after(b)})})()</script><script>(()=>{const t=document.querySelector(".pagehead nav.terug");if(!t||!("IntersectionObserver" in window))return;const c=t.cloneNode(true);c.classList.add("vast");c.hidden=true;document.body.appendChild(c);new IntersectionObserver(([e])=>{c.hidden=e.isIntersecting||e.boundingClientRect.top>0}).observe(t)})()</script><div class="dock" id="dock" hidden><span id="dockt"></span><a class="btn" href="/#lijst">Mijn lijst</a></div>
<script>(()=>{const K="lijst-erbij",get=()=>{try{return JSON.parse(localStorage.getItem(K)||"[]")}catch(e){return []}},put=v=>{try{localStorage.setItem(K,JSON.stringify(v));return true}catch(e){return false}},
cnt=()=>{try{return (JSON.parse(localStorage.getItem("lijst-v3")||"[]")||[]).length}catch(e){return 0}};
window.mark=()=>{const q=get(),u=new Set(q.map(x=>x.u));document.querySelectorAll(".add[data-o]").forEach(b=>{const o=JSON.parse(b.dataset.o);if(u.has(o.u)){b.textContent="✓ Klaar voor je lijst";b.classList.add("on")}});
const n=q.length,m=cnt(),d=document.getElementById("dock");if(!d)return;d.hidden=!(n||m);document.body.classList.toggle("hasdock",!!(n||m));document.getElementById("dockt").innerHTML=n?"<b>"+n+(n===1?" artikel":" artikelen")+"</b> klaar voor je lijst":m?"<b>Mijn lijst</b>: "+m+(m===1?" artikel":" artikelen"):"<b>Mijn lijst</b> is nog leeg"};
const gc=(p,t)=>{try{window.goatcounter&&goatcounter.count&&goatcounter.count({path:p,title:t||p,event:true})}catch(e){}};
document.addEventListener("click",ev=>{const out=ev.target.closest("[data-out]");if(out){gc("naar/"+out.dataset.out,"Doorklik");return}const b=ev.target.closest(".add[data-o]");if(!b)return;const o=JSON.parse(b.dataset.o),q=get();if(!q.some(x=>x.u===o.u)){q.push(o);if(!put(q)){b.textContent="Bewaren lukt niet in deze browser";return}gc("lijst/"+(o.term||o.n).toLowerCase(),"Op lijst")}mark()});mark()})()</script>'''
_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
_TAG = re.compile(r"<(/?)([a-zA-Z][a-zA-Z0-9]*)\b([^>]*?)(/?)>|<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>", re.S)
def uitklap(body):
    """Elke hoofdsectie (een h2 op het bovenste niveau tot de volgende) wordt een uitklapblok, net als de categorieën in de app.
    De eerste sectie staat open, de rest is dicht. Inhoud blijft in de HTML, dus Google leest alles."""
    depth, starts, stops = 0, [], []
    for m in _TAG.finditer(body):
        tok = m.group(0)
        if tok.startswith("<!--"): continue
        if tok.startswith("<script") or tok.startswith("<style"):
            if depth == 0: stops.append(m.start())
            continue
        close, name, attrs, selfc = m.group(1), m.group(2).lower(), m.group(3), m.group(4)
        if name in _VOID or selfc: continue
        if close: depth -= 1; continue
        if depth == 0:
            if name == "h2": starts.append(m.start())
            elif name in ("nav",) or (name == "a" and 'class="cta"' in attrs) or (name == "section" and 'class="faq"' in attrs): stops.append(m.start())
        depth += 1
    if len(starts) < 2: return body
    out, pos = [], 0
    for i, st in enumerate(starts):
        nxt = min([x for x in starts[i + 1:] + stops if x > st] or [len(body)])
        sec = body[st:nxt]
        h = re.match(r'<h2([^>]*)>(.*?)</h2>', sec, re.S)
        if not h: continue
        idm = re.search(r'\sid="([^"]+)"', h.group(1)); kop = re.sub(r"<a\b[^>]*>|</a>", "", h.group(2))
        out.append(body[pos:st])
        ida = ' id="%s"' % idm.group(1) if idm else ""
        out.append(f'<details class="subblok sectie"{ida}{" open" if i == 0 else ""}><summary><h2 class="subnaam">{kop}</h2></summary><div class="subin">{sec[h.end():]}</div></details>')
        pos = nxt
    out.append(body[pos:])
    return "".join(out)
KB_LINKS = [("/vergelijk/", [("prijs-per-kilo", "Prijs per kilo: zo vergelijk je eerlijk"), ("huismerk-of-a-merk", "Huismerk of A-merk")]),
            ("/aanbieding", [("wanneer-nieuwe-aanbiedingen", "Wanneer beginnen de nieuwe aanbiedingen?"), ("aanbiedingen-uitgelegd", "Hoeveel korting is 1+1 gratis echt?")]),
            ("/maaltijden/", [("weekmenu-maken", "Een weekmenu maken"), ("seizoensgroente", "Seizoensgroente")]),
            ("/categorie/", [("prijs-per-kilo", "Prijs per kilo uitgelegd"), ("huismerk-of-a-merk", "Huismerk of A-merk")]),
            ("/supermarkt/", [("goedkoopste-supermarkt-uitleg", "Welke supermarkt is het goedkoopst?")]),
            ("/goedkoopste-supermarkt/", [("goedkoopste-supermarkt-uitleg", "Welke supermarkt is het goedkoopst?")]),
            ("/boodschappen-per-week/", [("klein-budget", "Boodschappen doen met een klein budget")]),
            ("/eten-voor-50-euro-per-week/", [("klein-budget", "Boodschappen doen met een klein budget"), ("weekmenu-maken", "Een weekmenu maken")]),
            ("/studentenboodschappen/", [("klein-budget", "Boodschappen doen met een klein budget")]),
            ("/besparen/", [("klein-budget", "Klein budget"), ("tht-en-tgt", "THT en TGT"), ("invriezen", "Invriezen")]),
            ("/huismerk-of-a-merk/", [("huismerk-of-a-merk", "Huismerk of A-merk: wat is het verschil?")]),
            ("/glutenvrij/", [("dieet-op-het-etiket", "Wat betekent glutenvrij op het etiket?")]),
            ("/lactosevrij/", [("dieet-op-het-etiket", "Lactosevrij of zuivelvrij?")]),
            ("/vegan/", [("dieet-op-het-etiket", "Wat betekent vegan?")]),
            ("/halal/", [("dieet-op-het-etiket", "Wat betekent halal?")]),
            ("/allergie/", [("dieet-op-het-etiket", "Glutenvrij, lactosevrij, vegan: wat betekent het?")]),
            ("/voor-hulpverleners/", [("klein-budget", "Boodschappen doen met een klein budget")]),
            ("/voorraad-bijhouden/", [("voorraadkast", "Een slimme voorraadkast"), ("echte-aanbieding-herkennen", "Zo herken je een echte aanbieding")])]
# Producten die je op voorraad houdt (pagina /voorraad-bijhouden/ en een link vanaf hun vergelijkpagina).
VR_GROEPEN = [
    ("🧻 Huishouden", ["toiletpapier", "keukenrol", "vaatwastabletten", "afwasmiddel", "wasverzachter", "vuilniszakken"]),
    ("🪥 Verzorging", ["tandpasta", "shampoo", "douchegel", "deodorant"]),
    ("🥫 Voorraadkast", ["rijst", "spaghetti", "macaroni", "pindakaas", "tomatenblokjes", "passata", "bruine bonen", "tonijn", "zonnebloemolie", "olijfolie", "bloem", "suiker", "hagelslag", "houdbare melk"]),
    ("☕ Koffie", ["koffiebonen", "koffiepads", "filterkoffie"]),
    ("👶 Baby en huisdier", ["luiers", "billendoekjes", "kattenbrokken", "hondenbrokken"]),
]
VR_PAD = {f"/vergelijk/{slug(t)}/": t for _g, _ts in VR_GROEPEN for t in _ts}
VR_LINK_PADEN = ("/besparen/", "/boodschappen-per-week/", "/kassabon-scannen/", "/online-boodschappen/", "/eten-voor-50-euro-per-week/", "/studentenboodschappen/",
                 "/kennisbank/klein-budget/", "/kennisbank/invriezen/", "/kennisbank/tht-en-tgt/", "/kennisbank/goedkoop-boodschappen-gezin/", "/kennisbank/echte-aanbieding-herkennen/", "/voor-hulpverleners/")
# Te korte omschrijvingen (Ahrefs, 26 dec 2026: 126 pagina's) aanvullen met een zin die op dat soort pagina klopt.
# Van lang naar kort: de eerste die binnen 160 tekens past.
DESC_AANVULLING = [
    (("/product/", "/vergelijk/"), ("Vergelijk de prijs per supermarkt en zet het op je lijst. Elke dag bijgewerkt.", "Vergelijk de prijs per supermarkt, elke dag bijgewerkt.", "Elke dag bijgewerkt.")),
    (("/merkproducten/",), ("Vergelijk A-merken bij alle supermarkten, elke dag bijgewerkt.", "Elke dag bijgewerkt.")),
    (("/maaltijden/",), ("Bekijk de ingrediënten en de prijs per supermarkt.", "Met prijs per supermarkt.")),
    (("/aanbieding/", "/aanbiedingen/"), ("Zie meteen waar je het meest bespaart, elke dag bijgewerkt.", "Elke dag bijgewerkt.")),
    (("/glutenvrij/", "/vegan/", "/halal/", "/categorie/"), ("Zie direct welke supermarkt het goedkoopst is. Elke dag bijgewerkt.", "Zie direct waar je het minst betaalt.", "Elke dag bijgewerkt.")),
]
def vul_desc(path, desc):
    if len(desc) >= 110: return desc
    for z in next((zs for ps, zs in DESC_AANVULLING if path.startswith(ps)), ()):
        if "bijgewerkt" in z and "bijgewerkt" in desc: continue
        if z.startswith("Vergelijk") and "Vergelijk " in desc: continue
        nieuw = desc.rstrip() + ("" if desc.rstrip()[-1:] in ".!?…" else ".") + " " + z
        if len(nieuw) <= 160: return nieuw
    return desc
def page(path, title, desc, head_html, body_html, ld=None, actief="", extra_css="", og_title=None, og_img=None):
    # Google toont ongeveer 60 tekens titel en 155 tekens omschrijving: te lange titels zonder maand/jaar, omschrijvingen netjes inkorten.
    # Maand/jaar en merknaam achteraan zijn het minst waard: die vallen al weg boven 60 tekens (de rest pas boven 65).
    if len(title) > 60: title = re.sub(r"\s*\((januari|februari|maart|april|mei|juni|juli|augustus|september|oktober|november|december) \d{4}\)$", "", title)
    if len(title) > 60: title = re.sub(r"\s*\|\s*Boodschappenvergelijk$", "", title)
    if len(title) > 65: title = title.replace(" (alle merken)", "").replace(": vanaf ", ": ")
    if len(title) > 65: title = re.sub(r", goedkoopst bij [^,:]+$", "", title)
    if len(title) > 65: title = re.sub(r"(: € [\d,]+ per \w+) bij [^:]+$", r"\1", title)
    if len(title) > 65: title = re.sub(r"\s*\([^)]*\)", "", title)
    if len(title) > 65: title = title.replace(": waar is het goedkoopst?", ": prijs per supermarkt").replace(" vergelijken: goedkoopst bij ", ": goedkoopst bij ")
    if len(title) > 68: title = title[:title.rfind(" ", 0, 64)].rstrip(",:;–-") + "…"
    if len(desc) > 160:
        # Netjes inkorten: op een hele zin, anders op een bijzin met een punt erachter; pas als laatste redmiddel "…".
        stuk = desc[:158]
        zin = max(stuk.rfind(". "), stuk.rfind("! "), stuk.rfind("? "))
        deel = max(stuk.rfind("; "), stuk.rfind(": "), stuk.rfind(", "), stuk.rfind(" – "))
        if zin >= 60: desc = stuk[:zin + 1]
        elif deel >= 90: desc = stuk[:deel].rstrip(",;:–- ") + "."
        else: desc = desc[:desc.rfind(" ", 0, 155)].rstrip(",;:") + "…"
    desc = vul_desc(path, desc)
    body_html = uitklap(body_html)
    # Interne links naar de kennisbank die bij het onderwerp van de pagina passen (goed voor bezoekers en Google).
    _kb = next((v for k, v in KB_LINKS if path.startswith(k)), None)
    if _kb and not path.startswith("/kennisbank/"):
        body_html += '<p class="note kbtip">📚 Lees ook: ' + " · ".join(f'<a href="/kennisbank/{sl}/">{t}</a>' for sl, t in _kb) + '</p>'
    # Interne links naar de gids online boodschappen vanaf verwante pagina's (bezorgende supermarkten, besparen, ranglijsten).
    _om = re.match(r"/supermarkt/(ah|jumbo|plus|hoogvliet)/$", path)
    if path != "/online-boodschappen/" and (_om or re.match(r"/vergelijk-supermarkten/.*(ah|jumbo|plus|hoogvliet)", path) or path.startswith(("/besparen/", "/goedkoopste-supermarkt-in/", "/supermarkt-van-de-week/", "/kennisbank/", "/goedkoopste-supermarkt/", "/aanbiedingen/", "/boodschappen-per-week/", "/kassabon-scannen/", "/voorraad-bijhouden/", "/eten-voor-50-euro-per-week/", "/studentenboodschappen/"))):
        _onm = {"ah": "Albert Heijn", "jumbo": "Jumbo", "plus": "PLUS", "hoogvliet": "Hoogvliet"}.get(_om.group(1)) if _om else None
        # Stadspagina's: lokaal ("bezorgen in Rijssen"), goed voor zoekopdrachten met een plaatsnaam.
        _stad = re.match(r"(?:Goedkoopste supermarkt|Supermarkten) in ([^(:|]+?)\s*[(:|]", title) if path.startswith("/goedkoopste-supermarkt-in/") and not path.startswith("/goedkoopste-supermarkt-in/provincie-") else None
        body_html += ('<p class="note">🚚 ' + (f"Wat kost bezorgen bij {_onm}? " if _onm else f"Boodschappen laten bezorgen in {esc(_stad.group(1))}? " if _stad else "Laat je je boodschappen bezorgen? ")
                      + '<a href="/online-boodschappen/">Vergelijk de online supermarkten: bezorgkosten, abonnementen, Picnic en Crisp</a>'
                      + (" Of bezorgd wordt, hangt af van je postcode." if _stad else "") + '</p>')
    if path in VR_PAD:
        body_html += f'<p class="note">🏠 Altijd {esc(VR_PAD[path])} in huis? <a href="/voorraad-bijhouden/">Houd je voorraad bij met een minimum</a>: als het bijna op is, zie je dat meteen en staat het in één tik op je lijst.</p>'
    elif path in VR_LINK_PADEN:
        body_html += '<p class="note">🏠 Bijna op thuis? <a href="/voorraad-bijhouden/">Houd je voorraad bij</a> met een minimum per product. Zo koop je niets dubbel en vul je aan als het in de aanbieding is.</p>'
    _t = re.search(r'<nav class="terug".*?</nav>', head_html, re.S)
    if _t: body_html = body_html + _t.group(0).replace('class="terug"', 'class="terug onder"', 1)
    ldtag = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    return f'''<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{BASE}{path}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:locale" content="nl_NL"><meta property="og:site_name" content="Boodschappenvergelijk"><meta property="og:url" content="{BASE}{path}"><meta property="og:title" content="{esc(og_title or title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{BASE}{og_img or "/icons/og.png"}"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#0e7c4a">
{FAV}{FONT}<link rel="stylesheet" href="/stijl.css?v={quote(VERSIE)}"><script src="/fout.js?v={quote(VERSIE)}" defer></script>{f"<style>{extra_css}</style>" if extra_css else ""}{ldtag}{GC}</head><body>
{header(actief, path)}<main><div class="wrap pagehead">{head_html}</div><div class="wrap content">{body_html}</div></main>{FOOTER}{LISTJS}</body></html>'''
def schrijf(path, inhoud):
    p = os.path.join(OUT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(OUT, path.lstrip("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(inhoud)
# Labels: glutenvrij (in de productnaam) en caloriearm (EU-regel: hooguit 40 kcal per 100 g of 20 kcal per 100 ml).
GV_RE = re.compile(r"gluten ?vrij|gluten[- ]?free|zonder gluten|sans gluten|senza glutine", re.I)
def kcal_arm(kt):
    m = re.match(r"^(\d+(?:[.,]\d+)?) kcal per 100 (g|ml)$", kt or "")
    return bool(m) and float(m.group(1).replace(",", ".")) <= (20 if m.group(2) == "ml" else 40)
# Lactosevrij: met lactosevrij in de naam, of van nature zonder melk (plantaardige drinks en zuivelvervangers, vegan).
LV_RE = re.compile(r"lactose ?vrij|zonder lactose|lactose[- ]?free|laktosefrei|\bvegan\b|100% plantaardig|plantaardige? (?:drink|yoghurt|kwark|kaas|room|variatie|alternatief|boter|ijs)|soja ?drink|haver ?drink|havermelk|amandel ?drink|kokos ?drink|rijst ?drink|\balpro\b|\boatly\b|\bviolife\b", re.I)
# Vegan: met vegan of 100% plantaardig in de naam, plantaardige zuivel- en vleesvervangers, tofu/tempeh/seitan en volledig plantaardige merken.
VG_RE = re.compile(r"\bvegan\b|100% plantaardig|plantaardige? (?:drink|yoghurt|kwark|kaas|room|variatie|alternatief|boter|ijs|burger|gehakt|stukjes|balletjes|schnitzel|worst|kipstukjes|reepjes)|soja ?drink|haver ?drink|havermelk|amandel ?drink|kokos ?drink|rijst ?drink|\balpro\b|\boatly\b|\bviolife\b|\b(?:tofu|tempeh|seitan)\b", re.I)
VG_NIET = re.compile(r"gyoza|dumpling|loempia|niet vegan|aftersun|zonnebrand|spray|vitamine|supplement|capsule|tablet|shampoo|zeep|douche|creme voor|tandpasta|deodorant|lippen|nagel|make-up|mascara|\bmet (?:kip|ei|kaas|vlees)\b", re.I)
HALAL_RE = re.compile(r"\bhalal\b", re.I)
def is_vegan(naam): return bool(naam) and bool(VG_RE.search(naam)) and not VG_NIET.search(naam)
VG_SOORTEN = [  # (slug, naam, icoon, woorden in de productnaam); de eerste soort die past telt
    ("melk", "Plantaardige melk en drinks", "🥛", ["drink", "drank", "melk", "barista", "latte", "cappuccino", "shake", "calcium", "meal to go", "the original", "oatly haver", "no sugars", "ongezoet 1"]),
    ("yoghurt", "Plantaardige yoghurt en toetjes", "🥣", ["mild & creamy", "mild&creamy", "m&c", "alpro aardbei", "apple pie", "alpro matcha", "fresh original", "alpro protein", "yoghurt", "kwark", "skyr", "vla", "pudding", "dessert", "toetje", "mousse", "variatie", "griekse stijl"]),
    ("kaas", "Vegan kaas", "🧀", ["creamy original", "creamy orginal", "creamy strawberry", "greek white", "vioblock", "kaas", "cheese", "plakken", "geraspt", "mozzarella", "feta", "cheddar", "parmesan", "gouda", "smeerkaas", "roomkaas"]),
    ("vlees", "Vegan vleesvervangers en tofu", "🌱", ["burger", "gehakt", "worst", "schnitzel", "stukjes", "balletjes", "bal", "filet", "nugget", "kip", "shoarma", "kebab", "gyros", "bacon", "spek", "reepjes", "tofu", "tempeh", "seitan", "frikandel", "kroket", "bitterbal", "vegetarisch", "vlees", "slager", "hamburger", "braadworst", "rookworst", "tonijn", "vis", "rauwe ham", "paté", "pate", "kornet", "broodbeleg", "nuggets"]),
    ("boter", "Plantaardige boter, room en sauzen", "🧈", ["smeren", "smeerbaar", "halvarine", "minarine", "cooking", "olie", "aioli", "dip", "paturain", "cuisine", "kookroom", "bakken en braden", "boter", "room", "slagroom", "creme", "crème", "margarine", "mayo", "saus", "dressing", "pesto", "hummus", "spread"]),
    ("zoet", "Vegan koek, chocolade en ijs", "🍫", ["gums", "streken", "veters", "regenboog", "marshmallow", "winegum", "koek", "chocolade", "choco", "reep", "ijs", "cake", "wafel", "biscuit", "snoep", "drop", "cookie", "brownie", "hagelslag", "pasta", "taart"]),
    ("maaltijd", "Vegan maaltijden, soepen en snacks", "🍲", ["risotto", "tikka", "ravioli", "tortelloni", "gnocchi", "moussaka", "empanada", "falafel", "rendang", "roti", "saucijzen", "tenders", "kroepoek", "tortilla", "crackers", "baguet", "omelet", "vermicelli", "pizza", "maaltijd", "soep", "salade", "wrap", "curry", "noodle", "noedel", "snack", "chips", "lasagne", "quiche", "bowl"]),
]
def _vg_soort(naam):
    n = naam.lower()
    if re.search(r"cheesecake|\bijs\b|ijsje|ijsbeker|sorbet|magnum|cornetto|fruittella|mentos|lolli|pepermunt|wilhelmina|zwartwit|hondenkoppen|leeuwenkoppen|macaroon|tiramisu|treets|look-o-look|snoep|\bdrop|\bchoc\b|bites|repen|\bbar\b|\bdark\b|kitkat|ritter|nutella|praline|\bstol\b", n): return "zoet"
    if "gurt" in n: return "yoghurt"
    for sl, _, _, ws in VG_SOORTEN:
        if any(w in n for w in ws): return sl
    return "overig"
VG_PER = {}
for p in prods:
    if stores[p[0]].get("count") and is_vegan(p[1]): VG_PER.setdefault(_vg_soort(p[1]), []).append(p)
VG_LIJST = [(sl, nm_, ic) for sl, nm_, ic, _ in VG_SOORTEN + [("overig", "Overige vegan producten", "🛒", [])] if len({p[0] for p in VG_PER.get(sl, [])}) >= 2 and len(VG_PER.get(sl, [])) >= 5]
from eiwit import EIWIT
def eiwitrijk(term, kt=""):
    """EU-regel 'rijk aan eiwitten': minstens 20% van de energie uit eiwit (en hier ook minstens 5 g per 100 g)."""
    g = EIWIT.get((term or "").lower())
    if not g or g < 5: return False
    m = re.match(r"^(\d+(?:[.,]\d+)?) kcal per 100", kt or "")
    return g * 4 / float(m.group(1).replace(",", ".")) >= .2 if m and float(m.group(1).replace(",", ".")) > 0 else g >= 10
def labels(naam, kt="", term=""):
    return (('<span class="lbl gv">🌾 Glutenvrij</span>' if GV_RE.search(naam or "") else "")
            + ('<span class="lbl lv">🥛 Lactosevrij</span>' if LV_RE.search(naam or "") and not is_vegan(naam) else "")
            + ('<span class="lbl vg">🌱 Vegan</span>' if is_vegan(naam) else "")
            + ('<span class="lbl hl">Halal</span>' if HALAL_RE.search(naam or "") else "")
            + ('<span class="lbl arm">🥗 Caloriearm</span>' if kcal_arm(kt) else "")
            + ('<span class="lbl eiw">💪 Eiwitrijk</span>' if eiwitrijk(term, kt) else ""))

def crumbs(*items):
    # Duidelijk terug kunnen: een knop naar de bovenliggende pagina en naar Home, met daaronder het kruimelpad.
    ouder = [(t, h) for t, h in items if h]
    # Geen bovenliggende pagina (bijv. Aanbiedingen of Feestdagen): dan terug naar alle categorieën.
    if not ouder and not (items and items[-1][0] in ("Categorieën", "Alle categorieën")): ouder = [("Alle categorieën", "/categorie/")]
    terug = (f'<a class="tknop" href="{ouder[-1][1]}">← {esc(ouder[-1][0])}</a>' if ouder else "")
    html_ = (f'<nav class="terug" aria-label="Terug">{terug}<a class="tknop home" href="/">🏠 Home</a></nav>'
             + '<p class="crumbs"><a href="/">Home</a>' + "".join(f' › <a href="{h}">{esc(t)}</a>' if h else f" › {esc(t)}" for t, h in items) + "</p>")
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"}] +
          [{"@type": "ListItem", "position": i + 2, "name": t, **({"item": BASE + h} if h else {})} for i, (t, h) in enumerate(items)]}
    return html_, ld
def deel_html(tekst, path):
    """Delen via het deelmenu van de telefoon; anders via WhatsApp."""
    url = f"{BASE}{path}"
    return f'<p class="deel"><a class="btn-line deelknop" href="https://wa.me/?text={quote(tekst + " " + url)}" target="_blank" rel="noopener" data-deel="{esc(json.dumps({"t": tekst, "u": url}, ensure_ascii=False))}">📤 Delen</a></p>'
def nlg(n): return f"{n:,}".replace(",", ".")  # 3984 -> 3.984 (Nederlandse schrijfwijze in titels en teksten)
def faq_ld(faq): return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
def faq_html(faq): return '<section class="faq"><h2>Veelgestelde vragen</h2><div class="subblokken">' + "".join(f'<details class="subblok faqv"><summary><h3 class="subnaam">{esc(q)}</h3></summary><div class="subin"><p>{esc(a)}</p></div></details>' for q, a in faq) + "</div></section>"
def ajs(d):
    """JSON voor een HTML-attribuut tussen enkele aanhalingstekens: veel korter dan met &quot; (scheelt honderden KB op de aanbiedingenpagina's)."""
    return html.escape(json.dumps(d, ensure_ascii=False, separators=(",", ":")), quote=False).replace("'", "&#39;")
def addbtn(p, term):
    o = {"s": stores[p[0]]["id"], "n": p[1], "sz": p[4] or "", "p": round(eff(p), 2), "u": plink(p), "r": 1, "term": term}
    return f"<button type=\"button\" class=\"add\" data-o='{ajs(o)}'>+ Op mijn lijst</button>"
def offerbtn(o):
    d_ = {k: o.get(k) for k in ("s", "n", "sz", "p", "u", "t")}
    return f"<button type=\"button\" class=\"add\" data-o='{ajs(d_)}'>+ Op mijn lijst</button>"
def bij_stuks(o, los=None):
    n = stuks_nodig(o)
    return f'<span class="bijst">per stuk bij {n}' + (f"<br>los {eur(los)}" if los and los > o["p"] + .004 else "") + "</span>" if n else ""
def offer_card(o):
    lbl = f'<span class="pill">{esc(o["lbl"])}</span>' if o.get("lbl") else ""
    soon = f'<span class="soon">vanaf {kortdag(o["v"])}</span>' if o.get("v") and o["v"] > VANDAAG else ""
    was = bij_stuks(o, o.get("was")) or (f'<span class="was">{eur(o["was"])}</span>' if o.get("was") else "")
    pp = f'<span class="unit">{esc(per(o.get("pp"), o.get("eh")))}</span>' if o.get("pp") else ""
    t = f'<span class="till">t/m {kortdag(o["t"])}</span>' if o.get("t") else ""
    return (f'<li class="offer" data-c="{esc(o.get("c") or "Overig")}"{" data-z=1" if o.get("fh") and o["fh"][1] == 0 else ""}><span class="top2"><span class="shop">{esc(KORT.get(o["s"], NAMEN[o["s"]]))}</span>{lbl}{soon}</span>'
            f'<span><a class="on" href="{esc(o["u"])}" rel="nofollow noopener" target="_blank" data-out="{o["s"]}">{esc(o["n"])}</a> <span class="sz">{esc(o.get("sz") or "")}</span>{labels(o["n"], o.get("kc"), o.get("tm", ""))}</span>'
            + (f'<span class="kc">{esc(o["kc"])}</span>' if o.get("kc") else "") +
            f'<span class="prow">{tag(o["p"], "deal")}{was}{pp}</span>'
            + (f'<span class="oordeel {o["ds"]}">{"🔥" if o["ds"] == "top" else "👍" if o["ds"] == "ok" else "ℹ️" if o["ds"] == "let" else "⚠️"} {esc(o["dt"])}</span>' if o.get("ds") else "")
            + (f'<span class="fq {freq_txt(o["fh"])[1]}">📅 {esc(freq_txt(o["fh"])[0])}</span>' if o.get("fh") else "")
            + (f'<a class="pv" href="/vergelijk/{slug(o["tm"])}/">📈 Alle {esc(o["tm"])} vergelijken, met prijsverloop</a>' if o.get("tm") in PICKED else "")
            + f'{t}{offerbtn(o)}</li>')
def fout_knop(t, si, p):
    """Knopje "Klopt niet?" (afgehandeld in /fout.js)."""
    d = {"term": t, "winkel": NAMEN.get(stores[si]["id"], stores[si]["name"]), "naam": p[1] + (" " + p[4] if p[4] else ""), "link": plink(p), "prijs": eur(eff(p))}
    return f'<button type="button" class="fout" data-fout="{esc(json.dumps(d, ensure_ascii=False))}">Klopt niet?</button>'


# ---------- prijsgeschiedenis ----------
try: HIST = json.load(open(os.path.join(ROOT, "data", "historie.json")))
except Exception: HIST = {"dagen": [], "termen": {}, "eenheid": {}}
def _bron_vanaf(h):
    """Eerste meetdag na de laatste bronwissel. Op zo'n dag verspringt het hele mandje (middelste prijs per product over alle
    supermarkten) met meer dan 2,5%, omdat we andere of meer prijsbronnen zijn gaan gebruiken (bv. 29 november 2026: eigen
    prijzen uit de webwinkels in plaats van het open prijzenbestand). Metingen daarvóór zijn niet te vergelijken met die erna."""
    dg, tm = h.get("dagen", []), h.get("termen", {})
    mand, laatst = [], {}
    pk = [(t, q) for t, q, u in PAKKET if t in tm]
    # Producten die nooit bij minstens 3 supermarkten gemeten zijn, tellen niet mee (zelfde regel als de prijsindex).
    pk = [(t, q) for t, q in pk if any(sum(1 for x in tm[t].values() if i < len(x) and x[i]) >= 3 for i in range(len(dg)))]
    for i in range(len(dg)):
        for t, q in pk:
            v = sorted(x[i] for x in tm[t].values() if i < len(x) and x[i])
            if len(v) >= 3: laatst[t] = statistics.median(v)
        mand.append(sum(laatst[t] * q for t, q in pk) if len(laatst) == len(pk) else None)
    br = [i for i in range(1, len(mand)) if mand[i] and mand[i - 1] and abs(mand[i] / mand[i - 1] - 1) > .025]
    return br[-1] if br else 0
try: HIST_VANAF = _bron_vanaf(HIST)
except Exception as _e: HIST_VANAF = 0; print("bronwissel niet bepaald:", _e)
print("prijsgeschiedenis vergelijkbaar vanaf:", HIST["dagen"][HIST_VANAF] if HIST.get("dagen") else "-")
# Klein bestand voor de app: per product en winkel de laagste gewone prijs per eenheid van de bewaarde dagen (zonder vandaag).
if len(HIST["dagen"]) >= 30:
    laagste = {"sinds": HIST["dagen"][0], "eh": HIST["eenheid"], "t": {}}
    for t_, perw in HIST["termen"].items():
        m = {w: min(v for v in r[:-1] if v is not None) for w, r in perw.items() if any(v is not None for v in r[:-1])}
        if m: laagste["t"][t_] = {w: round(v, 3) for w, v in m.items()}
        # "Normale" prijs: het midden (mediaan) van de laatste 30 metingen, als er minstens 10 zijn.
        nm = {}
        for w, r in perw.items():
            v = sorted(x for x in r[:-1][-30:] if x is not None)
            if len(v) >= 10: nm[w] = round(v[len(v) // 2], 3)
        if nm: laagste.setdefault("n", {})[t_] = nm
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    json.dump(laagste, open(os.path.join(OUT, "data", "laagste.json"), "w"), ensure_ascii=False, separators=(",", ":"))
def kortdatum(d):
    d = datetime.date.fromisoformat(d); return f"{d.day} {MND[d.month - 1]}"
def prijsverloop(t, nu_laagst):
    """Grafiek (inline SVG) van de laagste en de middelste prijs per eenheid over de bewaarde dagen, met een kort oordeel."""
    reeks = HIST["termen"].get(t); dagen = HIST["dagen"]
    if not reeks or len(dagen) < 5: return ""
    laag, mid = [], []
    for i in range(len(dagen)):
        v = sorted(x[i] for x in reeks.values() if x[i] is not None)
        laag.append(v[0] if v else None); mid.append(v[len(v) // 2] if v else None)
    pts = [(i, a, b) for i, (a, b) in enumerate(zip(laag, mid)) if a is not None]
    if len(pts) < 5: return ""
    eh = eenheid(HIST["eenheid"].get(t, ""))
    lo, hi = min(p[1] for p in pts), max(max(p[1], p[2]) for p in pts)
    if hi - lo < .01: hi = lo + .01
    W, H, L, R, T, B = 640, 260, 110, 14, 20, 46
    x = lambda i: L + (W - L - R) * i / max(1, len(dagen) - 1)
    y = lambda v: T + (H - T - B) * (1 - (v - lo) / (hi - lo))
    lijn = lambda k: " ".join(f"{'M' if j == 0 else 'L'}{x(p[0]):.1f},{y(p[k]):.1f}" for j, p in enumerate(pts))
    gem = sum(p[1] for p in pts) / len(pts)
    nu = nu_laagst if nu_laagst is not None else pts[-1][1]
    laagste_max = max(p[1] for p in pts)
    if laagste_max - lo < .005:
        tekst = f"De laagste prijs per {eh} is sinds {kortdatum(dagen[0])} niet veranderd: {eur(lo)}."
        oordeel = None
    elif nu <= lo * 1.01: oordeel = f"Dit is de laagste prijs sinds {kortdatum(dagen[0])}."
    elif nu < gem * .97: oordeel = "Dat is lager dan gemiddeld: een goed moment om te kopen."
    elif nu > gem * 1.03: oordeel = "Dat is hoger dan gemiddeld."
    else: oordeel = "Dat is ongeveer de gemiddelde prijs."
    if oordeel is not None:
        tekst = (f"De laagste prijs per {eh} was sinds {kortdatum(dagen[0])} tussen {eur(lo)} en {eur(laagste_max)}, gemiddeld {eur(gem)}. "
                 f"Nu is de laagste prijs {eur(nu)}. {oordeel}")
    svg = (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(tekst)}" style="width:100%;height:auto;display:block">'
           f'<line x1="{L}" x2="{W - R}" y1="{y(lo):.1f}" y2="{y(lo):.1f}" stroke="var(--line)"/><line x1="{L}" x2="{W - R}" y1="{y(hi):.1f}" y2="{y(hi):.1f}" stroke="var(--line)"/>'
           f'<text x="{L - 10}" y="{y(hi) + 8:.1f}" text-anchor="end" font-size="22" fill="var(--muted)">{eur(hi)}</text><text x="{L - 10}" y="{y(lo) + 8:.1f}" text-anchor="end" font-size="22" fill="var(--muted)">{eur(lo)}</text>'
           f'<text x="{L}" y="{H - 8}" font-size="22" fill="var(--muted)">{kortdatum(dagen[0])}</text><text x="{W - R}" y="{H - 8}" text-anchor="end" font-size="22" fill="var(--muted)">{kortdatum(dagen[-1])}</text>'
           f'<path d="{lijn(2)}" fill="none" stroke="var(--muted)" stroke-width="3" stroke-dasharray="8 7"/>'
           f'<path d="{lijn(1)}" fill="none" stroke="var(--green)" stroke-width="5" stroke-linejoin="round"/></svg>')
    # Per winkel: nu, normaal (midden van de laatste 30 metingen) en de laagste prijs sinds de eerste meting.
    pw = []
    for w_, r_ in reeks.items():
        oud = [v for v in r_[:-1] if v is not None]
        if len(oud) < 10 or r_[-1] is None: continue
        norm_ = sorted(oud[-30:])[len(oud[-30:]) // 2]; laag_ = min(oud); nu_ = r_[-1]
        if nu_ < laag_ * .99: o_ = '<span class="low">Laagste prijs ooit</span>'
        elif nu_ <= norm_ * .95: o_ = f'<span class="low">{round((1 - nu_ / norm_) * 100)}% onder normaal</span>'
        elif nu_ >= norm_ * 1.08: o_ = '<span class="hoger">Duurder dan normaal</span>'
        else: o_ = '<span class="sub">Normale prijs</span>'
        pw.append((nu_, w_, norm_, laag_, o_))
    pw.sort()
    tabel = ""
    if len(pw) >= 2:
        tabel = (f'<h3>Is het nu een goede prijs? Per supermarkt</h3><div class="tblwrap"><table class="ptable hist"><thead><tr><th>Supermarkt</th><th style="text-align:right">Nu</th><th style="text-align:right">Normaal</th><th style="text-align:right">Laagste sinds {kortdatum(dagen[0])}</th></tr></thead><tbody>'
                 + "".join(f'<tr><td><b data-out="{esc(w_)}">{esc(NAMEN.get(w_, w_))}</b><br>{o_}</td><td class="p">{eur(nu_)}</td><td class="p">{eur(n_)}</td><td class="p">{eur(l_)}</td></tr>' for nu_, w_, n_, l_, o_ in pw)
                 + f'</tbody></table></div><p class="note">Prijzen per {esc(eh)}. Normaal is het midden van de laatste 30 metingen bij die winkel. Zo zie je of een aanbieding echt voordelig is.</p>')
    return (f'<h2>Prijsverloop van {esc(t)}</h2><div class="panel">{svg}<p class="note" style="margin:8px 0 0"><span style="color:var(--green);font-weight:700">━</span> laagste prijs per {esc(eh)} &nbsp; '
            f'<span style="color:var(--muted);font-weight:700">┅</span> middelste prijs van alle supermarkten</p></div><p>{esc(tekst)}</p>' + tabel)

# Seizoensproducten en hun seizoen (mm-dd t/m mm-dd).
SEIZOEN_TERMEN = {"oliebol": ("11-15", "12-31"), "appelflap": ("11-15", "12-31"), "kerststol": ("11-01", "12-26"), "glühwein": ("11-01", "12-31"), "gluhwein": ("11-01", "12-31"),
                  "gourmet": ("11-15", "12-31"), "pepernot": ("09-01", "12-05"), "kruidnot": ("09-01", "12-05"), "chocoladeletter": ("09-15", "12-05"), "speculaas": ("09-01", "12-31"),
                  "marsepein": ("10-15", "12-31"), "paasei": ("02-15", "04-25"), "advocaat": ("11-15", "12-31"), "champagne": ("12-01", "12-31")}
# Categorie -> (van, tot, feestdagpagina, linktekst): in die periode bovenaan de categoriepagina een link naar de feestdagpagina.
SEIZOEN_CAT = {"bakken": ("11-15", "12-31", "/oud-en-nieuw/", "🎆 Oliebollen en appelflappen voor oud en nieuw: alle supermarkten vergeleken"),
               "snoep-en-drop": ("09-01", "12-05", "/sinterklaas/", "🎁 Pepernoten en chocoladeletters voor Sinterklaas: alle supermarkten vergeleken"),
               # Januari = Veganuary (een maand plantaardig eten): link naar de vegan soortpagina, alleen als die gebouwd wordt (VG_LIJST).
               "melk": ("01-01", "01-31", "/vegan/melk/", "🌱 Veganuary: plantaardige melk en drinks bij alle supermarkten vergeleken"),
               "gehakt-en-burgers": ("01-01", "01-31", "/vegan/vlees/", "🌱 Veganuary: vegan vleesvervangers en tofu bij alle supermarkten vergeleken"),
               "yoghurt-kwark-en-vla": ("01-01", "01-31", "/vegan/yoghurt/", "🌱 Veganuary: plantaardige yoghurt en toetjes bij alle supermarkten vergeleken")}
made = []  # (pad, prioriteit)
from maaltijd_kosten import MAAL, I as MAAL_ING
# Per product de complete maaltijden waarin het zit (voor links vanaf de productpagina's).
MAAL_PER_TERM = {}
for _m in MAAL:
    for _r in _m["ing"]:
        if len(_r) > 3 and _r[3] == "v": continue
        for _t in {_r[0], *MAAL_ING.get(_r[0], ([],))[0]}:
            if _t in PICKED and _m not in MAAL_PER_TERM.get(_t, []): MAAL_PER_TERM.setdefault(_t, []).append(_m)
for _t in PICKED:
    if _t in VARIANT and _t not in MAAL_PER_TERM:
        for _z in VARIANT[_t]["zoek"]:
            for _m in MAAL_PER_TERM.get(_z, []) or [m for m in MAAL if any(r[0] == _z for r in m["ing"])]:
                if _m not in MAAL_PER_TERM.get(_t, []): MAAL_PER_TERM.setdefault(_t, []).append(_m)

# ---------- productpagina's ----------
EEN_WINKEL = 0
for t, rows in PICKED.items():
    name = cap(t); sl = slug(t); path = f"/vergelijk/{sl}/"
    goed = [r for r in rows if vergelijkbaar(t, r[1])] or rows
    (si0, p0) = goed[0]
    (siN, pN) = [r for r in goed if toon_unit(r[1])[1] == toon_unit(p0)[1]][-1]  # duurste in dezelfde eenheid (niet per stuk tegen per kilo)
    win, loser = NAMEN.get(stores[si0]["id"], stores[si0]["name"]), NAMEN.get(stores[siN]["id"], stores[siN]["name"])
    (u0, e0), (uN, eN) = toon_unit(p0), toon_unit(pN)
    eh = eenheid(e0)
    vanaf = f"{eur(u0)} per {eh}" if u0 is not None and eh else eur(eff(p0))
    besp = round((1 - u0 / uN) * 100) if u0 and uN and uN > u0 else 0
    # Titel noemt de winkels waar mensen op zoeken ("erwtensoep lidl prijs"), niet alleen de goedkoopste.
    _kort = {"ah": "AH", "dirk": "Dirk", "dekamarkt": "DekaMarkt"}
    _wk = []
    for _si, _ in rows:
        _id = stores[_si]["id"]; _n = _kort.get(_id, NAMEN.get(_id, stores[_si]["name"]))
        if _n not in _wk: _wk.append(_n)
    _voork = ["Lidl", "Aldi", "AH", "Jumbo", "Dirk", "PLUS", "Vomar", "Hoogvliet"]
    _wk.sort(key=lambda x: _voork.index(x) if x in _voork else 99)
    _p = eur(u0) + "/" + {"liter": "l", "kilo": "kg"}.get(eh, eh) if u0 is not None and eh else eur(eff(p0))
    if len(_wk) >= 4: title = f"{name} prijs {', '.join(_wk[:3])} en {len(_wk) - 3} meer: vanaf {_p}"
    elif len(_wk) >= 2: title = f"{name} prijs bij {', '.join(_wk[:-1])} en {_wk[-1]}: vanaf {_p}"
    else: title = f"{name} prijs: {_p} bij {win} ({MAAND})"
    # Max. ± 60 tekens (Google kort langere titels af): eerst minder winkels noemen, dan "vanaf" weglaten.
    if len(title) > 60 and len(_wk) >= 4: title = f"{name} prijs {', '.join(_wk[:2])} en {len(_wk) - 2} meer: vanaf {_p}"
    if len(title) > 60 and len(_wk) >= 2: title = title.replace(": vanaf ", ": ")
    # Nog steeds te lang (lange productnaam, > 65 tekens: Google knipt dan de prijs weg): minder winkels noemen, pas als laatste alleen naam + prijs.
    # Eerst wat page() ook doet (haakjes weg, bv. "(alle merken)"), alleen in de titel; daarna pas winkels schrappen.
    _tn = re.sub(r"\s*\([^)]*\)", "", name) if len(title) > 65 else name
    if len(title) > 65: title = re.sub(r"\s*\([^)]*\)", "", title)
    if len(title) > 65 and len(_wk) >= 3: title = f"{_tn} prijs {', '.join(_wk[:2])} en {len(_wk) - 2} meer: {_p}"
    if len(title) > 65 and len(_wk) >= 2: title = f"{_tn} prijs {_wk[0]} en {len(_wk) - 1} meer: {_p}"
    if len(title) > 65 and len(_wk) >= 2: title = f"{_tn} prijs: {_p}"
    desc = (f"{name} kost {vanaf} bij {win}" + (f" en {per(uN, eN)} bij {loser}" if uN and u0 and uN > u0 * 1.02 else "") +
            (f". Vergelijk {len(rows)} supermarkten" if len(rows) > 1 else f". Nu alleen te koop bij {win}") + (", inclusief de aanbiedingen van deze week" if any(offer_of(p) for _, p in rows) else "") + f". Prijzen van {DATUM}." + (f" Ongeveer {kcal_txt(t)}." if kcal_txt(t) else ""))
    c = CATOF.get(t)
    ch, cld = crumbs(*([(c[3], f"/categorie/{slug(c[3])}/"), (c[0], f"/categorie/{slug(c[0])}/")] if c else [("Alle producten", "/vergelijk/")]), (name, None))
    trs = ""
    for i, (si, p) in enumerate(rows):
        o = offer_of(p)
        unit = "" if not vergelijkbaar(t, p) else (per(*toon_unit(p)) or "inhoud onbekend")
        trs += (f'<tr{" class=win" if i == 0 else ""}><td><span class="shop">{esc(NAMEN.get(stores[si]["id"], stores[si]["name"]))}</span>{" <b class=sub style=display:inline;color:var(--green-dark)>Goedkoopst</b>" if i == 0 else ""}{" <span class=pill>" + esc(o["lbl"] or "aanbieding") + "</span>" if o else ""}<br>'
                f'<a href="{esc(plink(p))}" rel="nofollow noopener" target="_blank" data-out="{stores[si]["id"]}"><b>{esc(p[1])}</b></a><span class="sub">{esc(p[4] or "")}</span>{labels(p[1], kcal_txt(t), t)}{fout_knop(t, si, p)}{addbtn(p, t)}</td>'
                f'<td class="p">{tag(eff(p), "deal" if o else "")}{(bij_stuks(o, p[3]) or "<br><span class=was>" + eur(p[3]) + "</span>") if o else ""}<br><span class="unit">{esc(unit)}</span></td></tr>')
    acties = term_offers(t)
    actie_html = (f'<h2>{esc(name)} in de aanbieding</h2><ul class="offers">' + "".join(offer_card(o) for o in acties) + "</ul>") if acties else ""
    faq = [(f"Waar is {t} het goedkoopst?", f"{name} is nu het goedkoopst bij {win}: {p0[1]} kost {eur(eff(p0))}" + (f", dat is {per(u0, e0)}" if u0 else "") + "."),
           (f"Wat kost {t} bij de supermarkt?", f"Bij {len(rows)} supermarkten kost het voordeligste product tussen {eur(min(eff(p) for _, p in rows))} en {eur(max(eff(p) for _, p in rows))}, afhankelijk van merk en verpakking." if len(rows) > 1 else f"{name} is op dit moment alleen bij {win} te koop, voor {eur(eff(p0))}.")]
    # Zoekvraag "wat kost een kilo suiker" / "tomaten prijs per kg" (Bing 28 dagen: tientallen van zulke vragen): de prijs per kilo of liter
    # van het voordeligste en het duurste vergelijkbare product, alleen als beide in dezelfde eenheid staan.
    if eh in ("kilo", "liter") and u0 and uN and e0 == eN:
        faq.insert(2, (f"Wat kost een {eh} {t}?", (f"{name} kost nu van {per(u0, e0)} bij {win} tot {per(uN, eN)} bij {loser}" if uN > u0 * 1.02 else f"{name} kost nu {per(u0, e0)} bij {win}")
                       + f". Dat is per supermarkt het voordeligste vergelijkbare product, omgerekend naar 1 {eh}. Prijzen van {DATUM}."))
    # Zoekvraag "welke supermarkt heeft de beste aanbieding voor <product>": antwoord uit de acties van deze week (gesorteerd op prijs per kilo/liter).
    if acties:
        _b = acties[0]; _bw = NAMEN.get(_b["s"], _b["s"]); _ws = sorted({NAMEN.get(o["s"], o["s"]) for o in acties})
        faq.append((f"Welke supermarkt heeft de beste aanbieding voor {t}?", f"Deze week {_bw}: {_b['n']}" + (f" ({_b['sz']})" if _b.get("sz") else "") + f" voor {eur(_b['p'])}"
                    + (f", {per(_b['pp'], _b['eh'])}" if _b.get("pp") and _b.get("eh") else "") + (f", normaal {eur(_b['was'])}" if _b.get("was") else "") + (f", t/m {kortdag(_b['t'])}" if _b.get("t") else "") + "."
                    + (f" Ook in de aanbieding bij {', '.join(x for x in _ws if x != _bw)}." if len(_ws) > 1 else "") + f" Acties van {DATUM}."))
    else:
        faq.append((f"Staat {t} deze week in de aanbieding?", f"In de weekacties die wij op {DATUM} vinden, staat {t} nergens in de aanbieding. Zonder actie is {t} nu het goedkoopst bij {win}: {p0[1]} voor {eur(eff(p0))}."))
    kt = kcal_txt(t); kp = kcal_pak(t, p0)
    if kt: faq.append((f"Hoeveel calorieën zitten er in {t}?", f"{name} bevat gemiddeld ongeveer {kt}" + (f". Het goedkoopste product, {p0[1]} ({p0[4] or 'per stuk'}), is in totaal ongeveer {format(kp, ',').replace(',', '.')} kcal" if kp else "") + ". Dat is een richtwaarde; de precieze waarde staat op de verpakking."))
    if besp >= 5: faq.append((f"Hoeveel bespaar je op {t}?", f"Per {eh} is {win} {besp}% goedkoper dan {loser} ({per(u0, e0)} tegen {per(uN, eN)})."))
    # Mensen zoeken vooral op "<product> lidl prijs" of "<product> jumbo": geef per veelgezochte winkel een eigen antwoord.
    # Dirk erbij (30 dec 2026): Search Console/Bing "garam masala dirk" (plek 12), "gerookte zalm dirk", "dirk-prijzen"; Dirk-prijzen worden sinds 30 dec dagelijks volledig opgehaald.
    _VEEL = ("lidl", "ah", "jumbo", "aldi", "dirk")
    _per_winkel = {}
    for _si, _p in rows:
        _id = stores[_si]["id"]
        if _id in _VEEL and _id not in _per_winkel and _si != si0: _per_winkel[_id] = (_si, _p)
    for _id in _VEEL:
        if _id not in _per_winkel: continue
        _si, _p = _per_winkel[_id]; _wn = NAMEN.get(_id, stores[_si]["name"]); _o = offer_of(_p)
        _u, _e = toon_unit(_p) if vergelijkbaar(t, _p) else (None, None)
        _a = f"De voordeligste {t} bij {_wn} is nu {_p[1]}" + (f" ({_p[4]})" if _p[4] else "") + f" voor {eur(eff(_p))}" + (f", {per(_u, _e)}" if _u and _e else "")
        if _o: _a += f", in de aanbieding" + (f" ({_o['lbl']})" if _o.get("lbl") else "") + f", normaal {eur(_p[3])}"
        if _u and u0 and _e == e0 and _u > u0 * 1.02: _a += f". Bij {win} betaal je {per(u0, e0)}, dat is {round((1 - u0 / _u) * 100)}% minder"
        faq.append((f"Wat kost {t} bij {_wn}?", _a + f". Prijs van {DATUM}."))
    # Zoekvraag "<product> lidl (prijs)" terwijl Lidl er niet tussen staat: eerlijk zeggen waarom, en wat het elders kost.
    if "Lidl" not in _wk and not any(o.get("s") == "lidl" for o in acties):
        faq.append((f"Wat kost {t} bij Lidl?", f"Lidl zet de gewone prijzen van de meeste boodschappen niet online, en in de Lidl-aanbiedingen van {DATUM} vinden wij geen {t}. "
                    f"Daarom staat Lidl hier niet bij. Van de {len(rows)} supermarkt{'en' if len(rows) > 1 else ''} die wel online staan, is {t} nu het goedkoopst bij {win}: {p0[1]} voor {eur(eff(p0))}"
                    + (f", {per(u0, e0)}" if u0 else "") + ". Met een foto van je Lidl-kassabon kun je de Lidl-prijs toevoegen."))
    rel = [x for x in (c[2] if c else []) if x != t and x in PICKED][:24]
    mm = MAAL_PER_TERM.get(t, [])[:6]
    maalhtml = (f'<h2>Complete maaltijden met {esc(t)}</h2><ul class="links">' + "".join(f'<li><a href="/maaltijden/{x["slug"]}/">{esc(x["naam"])}</a></li>' for x in mm) + '</ul>') if mm else ""
    relhtml = (f"<h2>Meer uit {esc(c[0].lower())}</h2><ul class=\"links\">" + "".join(f'<li><a href="/vergelijk/{slug(x)}/">{esc(cap(x))}</a></li>' for x in rel) + "</ul>") if rel else ""
    head = ch + f"<h1>{esc(name)}: waar is het goedkoopst?</h1><p class=\"lead\">{esc(name)} koop je nu het voordeligst bij <b>{esc(win)}</b>" + (f": {esc(vanaf)}" if vanaf else "") + (f", {besp}% goedkoper dan bij {esc(loser)}." if besp >= 5 else ".") + f" <span class=\"sub\">Prijzen van {DATUM}.</span></p>"
    body = (f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Supermarkt en product</th><th style="text-align:right">Prijs</th></tr></thead><tbody>{trs}</tbody></table></div>'
            f'<p class="note">Prijzen van {DATUM}, gesorteerd op prijs per {esc(eh or "stuk")}. Per supermarkt het voordeligste vergelijkbare product. De prijs aan de kassa is leidend.</p>'
            + (f'<p class="kcal">🔥 Calorieën: ongeveer <b>{esc(kt)}</b> (gemiddelde richtwaarde, per merk iets anders).</p>' if kt else "") +
            f'<a class="cta" rel="nofollow" href="/?q={quote(t)}">Zet {esc(t)} op je boodschappenlijst</a>'
            + ('' if "Lidl" in _wk else f'<p class="note">🧾 Geen Lidl-prijs? Lidl zet die niet online. <a href="/lidl-bon/">Help mee met een foto van je Lidl-bon</a>.</p>')
            + f'{actie_html}{prijsverloop(t, min((eff_unit(p) for _, p in goed if eff_unit(p) is not None and vergelijkbaar(t, p)), default=None))}{faq_html(faq)}{maalhtml}{relhtml}')
    # Eén product (de soort) met een AggregateOffer: zo kan Google de prijsrange "van € x tot € y bij n winkels" tonen.
    # Geen losse Offers per winkel: dan ziet Google (en Ahrefs, 26 dec 2026: 4.211 pagina's) de pagina als verkooppagina, en
    # daarvoor is o.a. een productfoto verplicht. Wij verkopen niets; de prijzen per winkel staan gewoon in de tabel.
    _pr = [eff(p) for _, p in rows]
    ld = [cld, faq_ld(faq), {"@context": "https://schema.org", "@type": "Product", "name": cap(name), "description": desc,
          "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": f"{min(_pr):.2f}", "highPrice": f"{max(_pr):.2f}", "offerCount": len(rows)}}]
    _html = page(path, title, desc, head, body, ld, og_title=f"{name}: waar is het goedkoopst?")
    # Bij maar één supermarkt valt er niets te vergelijken: pagina blijft voor bezoekers, maar niet in Google en niet in de sitemap
    # (dunne pagina's drukken de kwaliteit van de hele site). Zodra een tweede winkel het product heeft, komt hij vanzelf terug.
    # Seizoensproducten (oliebollen in december, pepernoten in het najaar): in het seizoen wél in Google zodra er samen met de
    # aanbiedingen minstens drie winkels/acties zijn. Daarbuiten geldt de gewone regel: pas vanaf 3 supermarkten in Google
    # (2 winkels is te dun en vulde de lijst 'gevonden, niet geïndexeerd').
    _sz = next(((a, b) for w, (a, b) in SEIZOEN_TERMEN.items() if w in t), None)
    _in_seizoen = bool(_sz) and _sz[0] <= VANDAAG[5:] <= _sz[1]
    _dun = (len(rows) + len({o.get("s") for o in acties}) < 3) if _in_seizoen else len(rows) < 3
    if _dun:
        _html = _html.replace('<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex,follow">', 1); EEN_WINKEL += 1
    else:
        made.append((path, "0.7"))
    schrijf(path, _html)
print(len(PICKED), "productpagina's,", EEN_WINKEL, "met maar één winkel (noindex)")

# ---------- categorieën: hoofdgroepen met subcategorieën ----------
def winkels_txt(t):
    """Bij welke winkels het product te koop is, van goedkoop naar duur."""
    w = [NAMEN.get(stores[si]["id"], stores[si]["name"]) for si, _ in PICKED[t]]
    return f'<span class="wk">🏪 {"Alleen bij " if len(w) == 1 else f"Bij {len(w)} winkels: "}{esc(", ".join(w))}</span>'
def cat_rij(t):
    si, p = PICKED[t][0]
    kt = kcal_txt(t)
    return (f'<tr><td><a href="/vergelijk/{slug(t)}/"><b>{esc(cap(t))}</b></a><span class="sub">{esc(p[1])}</span>' + (f'<span class="kc">{esc(kt)}</span>' if kt else "") + labels(p[1], kt, t) + winkels_txt(t) + fout_knop(t, si, p) + f'{addbtn(p, t)}</td>'
            + f'<td class="wcol"><b>{esc(NAMEN.get(stores[si]["id"]))}</b></td><td class="p"><span class="wnm">{esc(NAMEN.get(stores[si]["id"]))}</span>{tag(eff(p))}<br><span class="unit">{esc(per(*toon_unit(p)) or "inhoud onbekend")}</span></td></tr>')
# Drank per verpakking onder een eigen kopje (zelfde indeling als pakGroep/perPak in site/index.html).
PAKGROEP = ["Losse flessen", "Flessen per pack", "Kratten", "Losse blikjes", "Blikjes per pack", "Trays", "Andere soorten"]
PAKSTART = re.compile(r"\b(fles|flesje|flesjes|flessen|beugelflessen|kinderflesjes|los|sixpack|blikjes|blikken|krat|mini|\d+ x)\b")
def pak_groep(t):
    s = t.lower()
    if re.search(r"\bkrat\b", s): return 2
    if re.search(r"\btray\b", s): return 5
    if re.search(r"\blos blik(je)?\b", s): return 3
    if re.search(r"\b(blikjes|blikken)\b", s): return 4
    if re.search(r"\b(flesjes|flessen|beugelflessen|kinderflesjes)\b", s) or re.search(r"\d+ x \d", s): return 1
    if re.search(r"\b(fles|flesje)\b", s): return 0
    return -1
def per_pak(items):
    g = {t: pak_groep(t) for t in items}
    if len({x for x in g.values() if x >= 0}) < 2: return [("", items)]
    def rest(t):
        s = t.lower(); m = PAKSTART.search(s); return s[m.start():] if m else s
    plek = {}
    for t in items: plek.setdefault(rest(t), len(plek))
    uit = {}
    for t in items: uit.setdefault(6 if g[t] < 0 else g[t], []).append(t)
    return [(PAKGROEP[k], sorted(uit[k], key=lambda t: (plek[rest(t)], items.index(t)))) for k in sorted(uit)]
def cat_tabel(items):
    kop = '<div class="tblwrap"><table class="ptable"><thead><tr><th>Product</th><th class="wcol">Goedkoopst bij</th><th style="text-align:right">Prijs</th></tr></thead><tbody>'
    return "".join((f'<h3 class="pakkop">{esc(k)}</h3>' if k else "") + kop + "".join(cat_rij(t) for t in ts) + '</tbody></table></div>' for k, ts in per_pak(items))
def winnaar(items):
    winst = {}
    for t in items: winst[PICKED[t][0][0]] = winst.get(PICKED[t][0][0], 0) + 1
    top = max(winst, key=winst.get); return top, winst[top]
# Categorienamen die een werkwoord of lichaamsdeel zijn, lopen niet in een zin ("Waar koop je bakken het goedkoopst?").
CAT_ZELFST = {"Bakken": "bakproducten", "Wassen": "wasproducten", "Afwassen": "afwasproducten", "Schoonmaken": "schoonmaakmiddelen",
              "Mond": "mondverzorging", "Haar": "haarverzorging", "Lichaam": "lichaamsverzorging", "Baby": "babyproducten",
              "Kat": "producten voor katten", "Hond": "producten voor honden", "Overige dieren": "producten voor andere dieren",
              "Soep, conserven en bakken": "soep, conserven en bakproducten", "Verzorging en baby": "verzorging en babyproducten",
              "Huisdieren": "producten voor huisdieren", "Huishouden": "huishoudproducten", "Diepvries": "diepvriesproducten"}
def cat_zelfst(naam): return CAT_ZELFST.get(naam, naam.lower())
def kost(nl):
    w = nl.split()[-1]
    return "kosten" if (w.endswith("en") or w.endswith("s")) and w not in ("wereldkeuken", "ijs", "vis", "keuken") else "kost"
def cat_faq(naam, items):
    # Veelgestelde vragen per categorie, alleen uit de prijsdata van vandaag ("goedkope thee", "lidl vis", "makreel lidl prijs").
    nl = cat_zelfst(naam); top, n = winnaar(items)
    vb = []
    for t in items[:3]:
        si, p = PICKED[t][0]; pu = per(*toon_unit(p))
        vb.append(f"{cap(t)} bij {NAMEN.get(stores[si]['id'], stores[si]['name'])} ({pu or eur(eff(p))})")
    faq = [(f"Waar koop je {nl} het goedkoopst?",
            f"{NAMEN.get(stores[top]['id'], stores[top]['name'])} is bij {n} van de {nlg(len(items))} producten het goedkoopst. Per product verschilt het, bijvoorbeeld: " + "; ".join(vb) + f". Prijzen van {DATUM}.")]
    tel = {}
    for t in items:
        for si, _ in PICKED[t]:
            w = NAMEN.get(stores[si]["id"], stores[si]["name"]); tel[w] = tel.get(w, 0) + 1
    if len(tel) >= 2:
        lijst = sorted(tel.items(), key=lambda kv: (-kv[1], kv[0]))
        faq.append((f"Bij welke supermarkten vergelijk je {nl}?",
                    f"We vergelijken {len(items)} soorten {nl} bij {len(tel)} supermarkten. Tussen haakjes hoeveel daarvan elke winkel heeft: " + ", ".join(f"{w} ({k})" for w, k in lijst) + "."))
    acties = []
    for t in items:
        for si, p in PICKED[t]:
            o = offer_of(p)
            if o: acties.append((cap(t), NAMEN.get(stores[si]["id"], stores[si]["name"]), o)); break
    if acties:
        faq.append((f"Zijn er aanbiedingen voor {nl}?",
                    f"Deze week {'is' if len(acties) == 1 else 'zijn'} {nlg(len(acties))} van de {nlg(len(items))} producten ergens in de aanbieding: " + "; ".join(f"{a} bij {w} ({o.get('lbl') or 'aanbieding'}, nu {eur(o['p'])})" for a, w, o in acties[:3]) + "."))
    # Zoekvragen "lidl vis", "makreel lidl prijs", "aldi flesjes water": per winkel de voordeligste producten uit deze categorie.
    for _id in ("lidl", "aldi"):
        _wn = NAMEN.get(_id, _id.capitalize()); _bij = []
        _gezien = set(); _n = 0
        for t in items:
            for si, p in PICKED[t]:
                if stores[si]["id"] == _id:
                    _n += 1
                    if p[1] not in _gezien:
                        _gezien.add(p[1]); _u, _e = toon_unit(p) if vergelijkbaar(t, p) else (None, None)
                        _bij.append((t, p, per(_u, _e) if _u and _e else "", offer_of(p) and "aanbieding" not in p[1].lower()))
                    break
        if _bij:
            _vb = "; ".join(f"{p[1]}" + (f" ({p[4]})" if p[4] else "") + f" {eur(eff(p))}" + (f", {pu}" if pu else "") + (" (aanbieding)" if o else "") for t, p, pu, o in _bij[:3])
            faq.append((f"Wat {kost(nl)} {nl} bij {_wn}?", f"Van de {nlg(len(items))} producten die we vergelijken, vinden we er {_n} bij {_wn}" + (", bijvoorbeeld" if _n > 1 else "") + f": {_vb}. Prijzen van {DATUM}."))
        elif _id == "lidl":
            faq.append((f"Wat {kost(nl)} {nl} bij Lidl?", f"Lidl zet de gewone prijzen van de meeste boodschappen niet online, en in de Lidl-aanbiedingen van {DATUM} vinden wij hier niets uit. "
                        f"Daarom staat Lidl hier niet bij. Met een foto van je Lidl-kassabon kun je de Lidl-prijs toevoegen."))
    return faq
def maal_links(items, kop):
    cm = []
    for t_ in items:
        for m_ in MAAL_PER_TERM.get(t_, []):
            if m_ not in cm: cm.append(m_)
    return (f'<h2>{esc(kop)}</h2><ul class="links">' + "".join(f'<li><a href="/maaltijden/{m_["slug"]}/">{esc(m_["naam"])}</a></li>' for m_ in cm[:9]) + '</ul>') if cm else ""
def cat_titel(naam, items):
    # Titel noemt de winkels waar mensen op zoeken ("lidl vis", "aldi flesjes water"); alleen winkels die echt in deze categorie voorkomen.
    _kort = {"ah": "AH", "dirk": "Dirk", "dekamarkt": "DekaMarkt"}; _voork = ["Lidl", "Aldi", "AH", "Jumbo", "Dirk", "PLUS", "Vomar", "Hoogvliet"]
    wk = []
    for t in items:
        for si, _ in PICKED[t]:
            _id = stores[si]["id"]; n = _kort.get(_id, NAMEN.get(_id, stores[si]["name"]))
            if n not in wk: wk.append(n)
    wk = sorted([w for w in wk if w in _voork], key=_voork.index)
    for k in (3, 2):
        if len(wk) > k:
            t = f"{naam} bij {', '.join(wk[:k])} en meer: goedkoopste per product"
            if len(t) <= 60: return t
    return f"{naam}: goedkoopste supermarkt per product ({MAAND})" if len(naam) < 22 else f"{naam}: prijzen vergeleken ({MAAND})"
GROEP_ITEMS = {}
catpaths = []
for g, gic in GROEPEN:
    subs = [(c, [t for t in c[2] if t in PICKED]) for c in SUBS[g]]
    subs = [(c, it) for c, it in subs if it]
    if not subs: continue
    alle = [t for _, it in subs for t in it]; GROEP_ITEMS[g] = (subs, alle)
    gpath = f"/categorie/{slug(g)}/"
    for c, items in subs:
        if slug(c[0]) == slug(g): continue
        path = f"/categorie/{slug(c[0])}/"
        top, n = winnaar(items)
        ch, cld = crumbs(("Categorieën", "/categorie/"), (g, gpath), (c[0], None))
        title = cat_titel(c[0], items)
        # Omschrijving binnen 160 tekens houden, anders kort page() hem af na het eerste product en valt de winnaar weg.
        # Zoveel voorbeelden noemen als er passen (4, 3, 2, 1 of geen).
        for _k in (4, 3, 2, 1, 0):
            _vb = items[:_k]
            _vbt = (", zoals " + (", ".join(_vb[:-1]) + " en " + _vb[-1] if len(_vb) > 1 else _vb[0])) if _vb else ""
            desc = (f"Waar koop je {cat_zelfst(c[0])} het goedkoopst? {nlg(len(items))} producten bij {AANTAL} supermarkten{_vbt}."
                    f" {NAMEN[stores[top]['id']]} is het vaakst de goedkoopste. Prijzen van {DATUM}.")
            if len(desc) <= 160: break
        if len(desc) > 160: desc = f"Waar koop je {cat_zelfst(c[0])} het goedkoopst? {nlg(len(items))} producten bij {AANTAL} supermarkten. {NAMEN[stores[top]['id']]} is het vaakst de goedkoopste."
        head = ch + f"<h1>{c[1]} {esc(c[0])} vergelijken</h1><p class=\"lead\">Per product de goedkoopste supermarkt. {esc(NAMEN[stores[top]['id']])} is bij {n} van de {nlg(len(items))} producten het voordeligst.</p>"
        broers = [x for x, _ in subs if x is not c]
        _ct = cat_tabel(items)
        body = (('<h2>Prijzen per verpakking</h2>' if _ct.startswith('<h3') else '') + _ct + (f'<h2>Meer in {esc(g.lower())}</h2><ul class="chips">' + "".join(f'<li><a href="/categorie/{slug(x[0])}/">{x[1]} {esc(x[0])}</a></li>' for x in broers) + "</ul>" if broers else "")
                + maal_links(items, f"Complete maaltijden met {c[0].lower()}") + f'<p><a href="{gpath}">Alles in {esc(g.lower())}</a> · <a href="/categorie/">Alle categorieën</a></p>'
                + '<a class="cta" href="/aanbiedingen/">Bekijk de aanbiedingen van deze week</a>')
        # In het seizoen: link naar de feestdagpagina (Search Console: "welke supermarkt heeft de lekkerste oliebollen" kwam op /categorie/bakken/ uit,
        # terwijl de oliebollen op /oud-en-nieuw/ staan; de losse oliebollenpagina is te dun en staat op noindex).
        _sc = SEIZOEN_CAT.get(slug(c[0]))
        if _sc and _sc[0] <= VANDAAG[5:] <= _sc[1] and (not _sc[2].startswith("/vegan/") or _sc[2].split("/")[2] in {x[0] for x in VG_LIJST}): body = f'<p class="tiplink"><a href="{_sc[2]}">{_sc[3]}</a></p>' + body
        _faq = cat_faq(c[0], items); body += faq_html(_faq)
        ld = [cld, faq_ld(_faq), {"@context": "https://schema.org", "@type": "ItemList", "name": c[0], "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/vergelijk/{slug(t)}/", "name": cap(t)} for i, t in enumerate(items)]}]
        schrijf(path, page(path, title, desc, head, body, ld, actief="/categorie/"))
        catpaths.append((c, path, items)); made.append((path, "0.7"))
    # hoofdgroep: alle subcategorieën onder elkaar
    top, n = winnaar(alle)
    ch, cld = crumbs(("Categorieën", "/categorie/"), (g, None))
    title = cat_titel(g, alle)
    desc = (f"{g} vergelijken: " + ", ".join(c[0].lower() for c, _ in subs[:5]) + f". {nlg(len(alle))} producten bij {AANTAL} supermarkten, "
            f"{NAMEN[stores[top]['id']]} is het vaakst de goedkoopste. Prijzen van {DATUM}.")
    head = (ch + f"<h1>{gic} {esc(g)} vergelijken</h1><p class=\"lead\">{nlg(len(alle))} producten in {len(subs)} groepen. {esc(NAMEN[stores[top]['id']])} is bij {n} producten het voordeligst. <span class=\"sub\">Prijzen van {DATUM}.</span></p>"
            + ('<p class="note">Tik op een soort om de producten te zien.</p>' if len(subs) > 1 else ""))
    body = ('<div class="subblokken">' + "".join(f'<details class="subblok" id="{slug(c[0])}"><summary><h2 class="subnaam">{c[1]} {esc(c[0])}</h2><span class="subn">{len(items)}</span></summary><div class="subin">{cat_tabel(items)}<p class="note"><a href="/categorie/{slug(c[0])}/">Alles over {esc(c[0].lower())}</a></p></div></details>' for c, items in subs) + '</div>'
            if len(subs) > 1 else "".join(cat_tabel(items) for c, items in subs))
    body += (maal_links(alle, f"Complete maaltijden met {g.lower()}") + '<h2>Andere categorieën</h2><ul class="links">' +
             "".join(f'<li><a href="/categorie/{slug(x)}/">{xi} {esc(x)}</a></li>' for x, xi in GROEPEN if x != g) + '</ul><a class="cta" href="/aanbiedingen/">Bekijk de aanbiedingen van deze week</a>')
    _faq = cat_faq(g, alle); body += faq_html(_faq)
    ld = [cld, faq_ld(_faq), {"@context": "https://schema.org", "@type": "ItemList", "name": g, "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/vergelijk/{slug(t)}/", "name": cap(t)} for i, t in enumerate(alle)]}]
    schrijf(gpath, page(gpath, title, desc, head, body, ld, actief="/categorie/"))
    made.append((gpath, "0.8"))
head = crumbs(("Categorieën", None))[0] + "<h1>Boodschappen vergelijken per categorie</h1><p class=\"lead\">Kies een categorie en zie per product welke supermarkt het goedkoopst is.</p>"
def _cl(href, kop, items): return f'<div class="cl"><h2 class="clk"><a href="{href}">{kop}</a></h2><p class="cls">' + " · ".join(f'<a href="{h}">{esc(t)}</a>' for h, t in items) + '</p></div>'
body = ('<div class="catlijst">' + "".join(_cl(f"/categorie/{slug(g)}/", f"{gi} {esc(g)}", [(f"/categorie/{slug(c[0])}/", c[0]) for c, _ in GROEP_ITEMS[g][0] if slug(c[0]) != slug(g)])
               for g, gi in GROEPEN if g in GROEP_ITEMS)
        + _cl("/dieet/", "🥗 Dieet en leefstijl", [("/glutenvrij/", "Glutenvrij"), ("/lactosevrij/", "Lactosevrij"), ("/vegan/", "Vegan"), ("/halal/", "Halal"), ("/koosjer/", "Koosjer"), ("/eiwitrijk/", "Eiwitrijk"), ("/maaltijden/caloriearm/", "Caloriearm"), ("/allergie/", "Allergie")])
        + _cl("/vegan/", "🌱 Vegan", [(f"/vegan/{sl}/", nm_) for sl, nm_, ic in VG_LIJST] + [("/maaltijden/vegan/", "Vegan maaltijden")]) + '</div>')
schrijf("/categorie/", page("/categorie/", f"Alle categorieën: boodschappen vergelijken ({MAAND})", f"Vergelijk {nlg(len(PICKED))} boodschappen in {len(catpaths)} categorieën bij {AANTAL} supermarkten: groente, diepvries, zuivel, vlees, frisdrank, bier, huishouden en meer.", head, body, actief="/categorie/"))
made.append(("/categorie/", "0.6"))
lis = "".join(f'<li><a href="/vergelijk/{slug(t)}/">{esc(cap(t))}</a></li>' for t in sorted(PICKED))
schrijf("/vergelijk/", page("/vergelijk/", f"Alle {nlg(len(PICKED))} producten vergelijken bij {AANTAL} supermarkten", f"Van halfvolle melk tot wasmiddel: zie voor {nlg(len(PICKED))} producten bij welke supermarkt ze het goedkoopst zijn. Prijzen van {DATUM}.",
    crumbs(("Alle producten", None))[0] + f"<h1>Alle producten vergelijken</h1><p class=\"lead\">Kies een product en zie bij welke supermarkt het nu het goedkoopst is.</p>", f'<ul class="links">{lis}</ul><a class="cta" href="/">Maak je boodschappenlijst</a>'))
made.append(("/vergelijk/", "0.6"))

# ---------- aanbiedingen ----------
# Elke aanbieding krijgt de subcategorie (sc) van de producten, zodat ze dezelfde indeling hebben. De app leest data/aanbiedingen.json.
def _deel_in(o):
    naam = o["n"] + " " + (o.get("sz") or "")
    groep = o.get("c") or "Overig"
    # Vogelvoer met fruit in de naam ("Vogelvoermix dennenappels") is geen fruit: dan alleen bij de huisdieren zoeken.
    if groep == "Overig" and re.search(r"\bvogel|\bvetbol|voedersilo", naam.lower()): groep = "Huisdieren"
    c = subcat_van(naam, groep)  # zonder groep ("Overig") wordt in alle groepen gezocht
    if not c and eerste_woord(o["n"]) in MERKKAART:  # geen soort gevonden: dan de soort die bij het merk hoort
        k = MERKKAART[eerste_woord(o["n"])]; c = (k, 0, None)
    if c:
        o["sc"], o["c"] = c[0][0], c[0][3]
        k = kcal_txt(c[2]) if c[2] else None
        if k: o["kc"] = k  # calorieën van de productsoort
        if c[2]: o["tm"] = c[2]; _oordeel(o, c[2])
    return bool(c)
_TERMPROD = {}
def _historie_check(o, term):
    """Is het een echte aanbieding? Vergeleken met de prijzen van dezelfde soort bij dezelfde winkel van de afgelopen weken."""
    if not o.get("pp") or o.get("ds") == "duur" or HIST.get("eenheid", {}).get(term) != o.get("eh"): return
    r = (HIST.get("termen", {}).get(term, {}).get(o.get("s")) or [])[HIST_VANAF:]  # alleen metingen sinds de laatste bronwissel
    oud = [v for v in r[:-1] if v is not None]
    if len(oud) < 10: return
    eh = {"kg": "kilo", "l": "liter", "st": "stuk"}.get(o["eh"], o["eh"])
    wn = NAMEN.get(o["s"], o["s"])
    normaal = sorted(oud[-30:])[len(oud[-30:]) // 2]
    if not (normaal * .3 < o["pp"] < normaal * 3): return  # andere maat of soort: niets zeggen
    zes = [v for v in oud[-42:]]
    if o["pp"] < min(oud) * .99 and o.get("ds") != "top":
        o["ds"], o["dt"] = "top", f"Echte korting: goedkoper dan de gewone prijs van alle {term} bij {wn} sinds {kortdatum(HIST['dagen'][HIST_VANAF])}"
    elif o["pp"] >= normaal and o.get("ds") != "top":
        o["ds"], o["dt"] = "let", f"Let op: bij {wn} is {term} zonder actie al te koop vanaf {eur(normaal)} per {eh}"
    elif zes and o["pp"] > min(zes) * 1.05 and o.get("ds") is None:
        o["ds"], o["dt"] = "let", f"De afgelopen weken was {term} bij {wn} al eens {eur(min(zes))} per {eh}"
def _oordeel(o, term):
    """Eerlijk oordeel per actie: vergeleken met de gewone prijs per kilo/liter/stuk van dezelfde soort bij alle supermarkten."""
    _oordeel0(o, term); _historie_check(o, term)
def _oordeel0(o, term):
    if not o.get("pp") or not o.get("eh") or term not in PICKED: return
    gewoon = [(p[5], si) for si, p in PICKED[term] if p[6] == o["eh"] and p[5] and vergelijkbaar(term, p)]
    if len(gewoon) < 2: return
    best, bsi = min(gewoon)
    if o["pp"] < best * .3 or o["pp"] > best * 4: return  # waarschijnlijk een andere maat of soort: geen oordeel
    eh = {"kg": "kilo", "l": "liter", "st": "stuk"}.get(o["eh"], o["eh"])
    if o["pp"] <= best * .97: o["ds"], o["dt"] = "top", f"Laagste prijs per {eh} van alle winkels"
    elif o["pp"] <= best * 1.10: o["ds"], o["dt"] = "ok", "Goede prijs, vergeleken met alle winkels"
    else:
        # Nepkorting: hetzelfde merk is bij een andere supermarkt zonder actie duidelijk goedkoper.
        merk = eerste_woord(o["n"])
        if merk in HUISMERK_W or len(merk) < 3 or merk in norm(term): return  # geen merk, maar de soort zelf (blauwe bessen)
        if term not in _TERMPROD: _TERMPROD[term] = [p for p in matches(term) if p[5] and id(p) not in BAD]
        ow = {w for w in norm(o["n"]) if len(w) > 2 and not w[0].isdigit()}
        o_inh = o["p"] / o["pp"] if o["pp"] else 0
        def lijkt(p):
            pw = {w for w in norm(p[1]) if len(w) > 2 and not w[0].isdigit()}
            if not ow or len(ow & pw) / len(ow | pw) < .6: return False
            inh = p[3] / p[5] if p[5] else 0
            return o_inh > 0 and inh > 0 and 1 / 1.4 <= inh / o_inh <= 1.4  # ongeveer even grote verpakking
        zelfde = [(p[5], p[0]) for p in _TERMPROD[term] if eerste_woord(p[1]) == merk and p[6] == o["eh"] and stores[p[0]]["id"] != o["s"] and lijkt(p)]
        if zelfde:
            b2, s2 = min(zelfde)
            if o["pp"] * .3 < b2 <= o["pp"] * .85: o["ds"], o["dt"] = "duur", f"Zelfde merk zonder actie goedkoper: {eur(b2)} per {eh} bij {NAMEN.get(stores[s2]['id'], stores[s2]['name'])}"
_od = json.load(open(os.path.join(ROOT, "data", "aanbiedingen.json")))
_n = sum(_deel_in(o) for o in _od.get("offers", []))
for o in OFFERS: _deel_in(o)
# Hoe vaak was dit product eerder in de aanbieding? (data/actiehistorie.json, dagelijks bijgewerkt door de prijzen-bot)
import actiehistorie as _ah
try: ACTIEH = json.load(open(_ah.PAD))
except Exception: ACTIEH = {"sinds": {}, "p": {}}
def _frequentie(o):
    """o["fh"] = [n, c]: in de n weken vóór deze actie was hij c keer eerder in de aanbieding (alleen als we minstens 3 weken weten)."""
    s = o.get("s")
    if s not in ACTIEH["sinds"] or not o.get("t"): return
    t = _ah.dag(o["t"]); start = _ah.dag(o["v"]) if o.get("v") else min(t - 6, _ah.dag(VANDAAG))
    n = min(26, (start - _ah.dag(ACTIEH["sinds"][s])) // 7)
    if n < 3: return
    eerder = {_ah.datum(x) for x in ACTIEH["p"].get(_ah.sleutel(o), []) if start - n * 7 <= x < start}
    o["fh"] = [n, len({datetime.date.fromisoformat(x).isocalendar()[:2] for x in eerder})]
for o in _od.get("offers", []): _frequentie(o)
for o in OFFERS: _frequentie(o)
def freq_txt(fh):
    """(tekst, soort) bij o["fh"]; zelfde tekst als freqTxt() in de app."""
    n, c = fh
    if c == 0: return (f"Zeldzaam: de afgelopen {n} weken niet in de aanbieding" if n >= 8 else f"De afgelopen {n} weken niet in de aanbieding"), "zeld"
    if c >= n * .5: return f"Vaak in de aanbieding: {c} van de afgelopen {n} weken, geen haast", "vaak"
    return f"{c} van de afgelopen {n} weken ook in de aanbieding", "af"
json.dump(_od, open(os.path.join(OUT, "data", "aanbiedingen.json"), "w"), ensure_ascii=False, separators=(",", ":"))
# Ook in kleine delen (data/aanbiedingen-0.json ...): de app leest die zonder dat de telefoon hapert. Aantal staat in winkels.json.
_ao = _od.get("offers", [])
AANB_DELEN = max(1, -(-len(_ao) // 1500))
for k in range(AANB_DELEN):
    json.dump({"offers": _ao[k * 1500:(k + 1) * 1500]}, open(os.path.join(OUT, "data", f"aanbiedingen-{k}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(_n, "van", len(_od.get("offers", [])), "aanbiedingen in een subcategorie ingedeeld")
# De eerste OFF_EERST kaarten staan direct in de pagina, de rest in <template id="meer">: die komt erbij in stukjes van 40 zodra je
# naar beneden scrolt, of in één keer als je een categorie kiest. 500+ kaarten tegelijk opmaken blokkeerde de telefoon (Lighthouse:
# /aanbiedingen/ en /aanbiedingen/jumbo/ 92-93, vrijwel alles 'Style & Layout').
OFF_EERST = 48
OFFJS = '''<script>(()=>{const g=document.getElementById("grid"),c=document.getElementById("cnt"),m=document.getElementById("meer"),T=c?c.textContent:"";let o=null;const er=n=>{if(!m)return;const f=document.createDocumentFragment();while(n-->0&&m.content.firstElementChild)f.append(m.content.firstElementChild);g.append(f);window.mark&&mark();if(!m.content.firstElementChild&&o){o.disconnect();o=null}};if(m){const s=document.createElement("div");s.style.height="1px";m.before(s);if("IntersectionObserver" in window){o=new IntersectionObserver(e=>{if(e[e.length-1].isIntersecting){er(40);if(o){o.unobserve(s);o.observe(s)}}},{rootMargin:"1500px"});o.observe(s)}else er(1e4)}document.addEventListener("change",e=>{const s=e.target.closest("[data-fcsel]");if(!s||!g)return;const v=s.value;if(v)er(1e4);let n=0;g.querySelectorAll(":scope>li").forEach(l=>{const h=!!v&&(v==="zeld"?l.dataset.z!=="1":l.dataset.c!==v);l.hidden=h;if(!h)n++});if(c)c.textContent=v?n:T})})()</script>'''
per_winkel = {}
for o in OFFERS: per_winkel.setdefault(o["s"], []).append(o)
per_winkel.setdefault("nettorama", [])  # pagina bestaat altijd (homepage linkt ernaar), ook in een week zonder uitgelezen folder
# Ook als het ophalen bij een winkel een tijd mislukt en de acties verlopen zijn: de pagina blijft bestaan (geen 404),
# met een eerlijke melding en een link naar de folder op de site van de winkel zelf.
try: OPHAAL_STATUS = json.load(open(os.path.join(ROOT, "data", "status.json")))
except Exception: OPHAAL_STATUS = {}
for _s in OPHAAL_STATUS:
    if _s in NAMEN: per_winkel.setdefault(_s, [])
WINKEL_FOLDER = {"ah": "https://www.ah.nl/bonus", "jumbo": "https://www.jumbo.com/aanbiedingen/nu", "lidl": "https://www.lidl.nl/c/service-contact-folders/s10008124",
                 "aldi": "https://www.aldi.nl/aanbiedingen.html", "plus": "https://www.plus.nl/aanbiedingen", "dirk": "https://www.dirk.nl/aanbiedingen",
                 "dekamarkt": "https://www.dekamarkt.nl/aanbiedingen", "hoogvliet": "https://www.hoogvliet.com/aanbiedingen", "poiesz": "https://www.poiesz-supermarkten.nl/aanbiedingen",
                 "nettorama": "https://www.nettorama.nl/actiefolder"}
winkels_o = sorted(per_winkel, key=lambda s: NAMEN[s])
def chips_o(cur):
    return '<nav class="chips raster" aria-label="Supermarkten">' + f'<a class="chip{" on" if not cur else ""}" href="/aanbiedingen/">Alle winkels</a>' + "".join(f'<a class="chip{" on" if cur == s else ""}" href="/aanbiedingen/{s}/">{esc(NAMEN[s])}</a>' for s in winkels_o) + "</nav>"
AP_MERKEN = [("coca-cola", "Coca-Cola"), ("pepsi-max", "Pepsi Max"), ("red-bull", "Red Bull"), ("ben-jerrys", "Ben & Jerry's"), ("ijs", "IJs"), ("hertog-jan", "Hertog Jan"), ("heineken", "Heineken"),
             ("dolce-gusto", "Dolce Gusto"), ("koffiecups", "Koffiecups"), ("douwe-egberts", "Douwe Egberts"), ("mosselen", "Mosselen"), ("pizza", "Pizza"), ("pampers", "Pampers"), ("ariel", "Ariel"), ("lays", "Lay's")]
AP_LINKS = [("krat-bier", "Krat bier"), ("pils", "Bier"), ("gehakt", "Gehakt"), ("kipfilet", "Kipfilet"), ("koffie", "Koffie"), ("wasmiddel", "Wasmiddel"), ("luiers", "Luiers"),
            ("cola", "Cola en frisdrank"), ("toiletpapier", "Toiletpapier"), ("kaas", "Kaas"), ("eieren", "Eieren"), ("chips", "Chips"), ("wijn", "Wijn"), ("boter", "Boter")]
# Vaste feiten per winkel (nagekeken op de eigen site van de winkel). Alleen wat klopt; geen winkel krijgt een voorkeursplek.
WINKEL_FAQ = {
    "nettorama": [("Wanneer verschijnt de Nettorama folder van volgende week?", "Nettorama zet de folder van volgende week op vrijdag vanaf 17.00 uur online. De aanbiedingen gelden van maandag tot en met zondag. Zodra de nieuwe folder er is, staan de acties hier bij Nettorama aanbiedingen volgende week."),
                  ("Heeft Nettorama een webwinkel met prijzen?", "Nee. Nettorama heeft geen webwinkel en zet geen losse prijzen online, alleen de weekfolder. Daarom lezen wij elke week de acties uit die folder en zetten ze hier op een rij, met per actie de prijs per kilo of liter."),
                  ("Wat betekent 'Folderaanbieding' bij Nettorama?", "Dat de prijs uit de actiefolder van Nettorama van deze week komt. Het is dus een aanbieding, geen vaste prijs. Bij twijfel geldt de prijs in de winkel en in de folder zelf."),
                  ("Is Nettorama goedkoop?", "Nettorama noemt zich merkendiscount: veel A-merken voor een lage prijs. In de prijspeilingen van de Consumentenbond hoort Nettorama samen met Dirk bij de goedkoopste supermarkten. Hier zie je per actie of hetzelfde soort product bij een andere supermarkt nog goedkoper is.")],
    "lidl": [("Wanneer verschijnt de Lidl folder van volgende week?", "Lidl zet de folder van volgende week meestal op donderdag al online. De aanbiedingen uit die folder gelden vanaf maandag, tot en met zondag. Zodra de acties bekend zijn, staan ze op de pagina Lidl aanbiedingen volgende week."),
             ("Wat zijn de Lidl weekenddeals?", "Naast de weekfolder heeft Lidl een aparte folder met weekenddeals. Die acties beginnen op donderdag en lopen tot en met zondag. Ze staan hier tussen de gewone aanbiedingen, met de einddatum erbij."),
             ("Wat is Lidl Plus?", "Lidl Plus is de gratis app van Lidl. Sommige acties gelden alleen als je die app bij de kassa laat scannen. Op deze pagina staat dan 'met Lidl Plus' bij de prijs.")],
}
FOLDER_LINK = {"lidl": "https://www.lidl.nl/c/service-contact-folders/s10008124", "nettorama": "https://www.nettorama.nl/actiefolder"}
def offers_page(cur, lst):
    nu_ = [o for o in lst if not o.get("v") or o["v"] <= VANDAAG]; straks = [o for o in lst if o.get("v") and o["v"] > VANDAAG]
    nu_.sort(key=lambda o: (-o["pct"], o["p"])); straks.sort(key=lambda o: (o["v"], -o["pct"]))
    path = f"/aanbiedingen/{cur}/" if cur else "/aanbiedingen/"
    eind_tel = {}
    for o in nu_:
        if o.get("t"): eind_tel[o["t"]] = eind_tel.get(o["t"], 0) + 1
    eind = max(eind_tel, key=eind_tel.get) if eind_tel else None
    beste = nu_[0] if nu_ else None
    # Als voorbeeld liefst een levensmiddel (geen kweekkast of wasmiddel in de zoekresultaten).
    _geen_eten = ("Overig", "Huishouden", "Verzorging en baby", "Huisdieren")
    _eten = [o for o in nu_ if (o.get("c") or "Overig") not in _geen_eten and o["pct"] <= .75]
    # Lidl zet bij eten vaak geen van-prijs online: dan liever een levensmiddel zonder bekende korting dan vogelvoer van € 52,99.
    if not _eten: _eten = [o for o in nu_ if (o.get("c") or "Overig") not in _geen_eten]
    if _eten: beste = _eten[0]
    # Wat ons onderscheidt van een folder: we vergelijken elke actie met de andere supermarkten.
    n_top = sum(1 for o in nu_ if o.get("ds") == "top"); n_let = sum(1 for o in nu_ if o.get("ds") == "let")
    if cur:
        nm = NAMEN[cur]; naam_actie = "Bonus" if cur == "ah" else "aanbiedingen"
        _wk = datetime.date.fromisoformat(VANDAAG).isocalendar()[1]
        title = (f"AH Bonus deze week (week {_wk}): {nlg(len(nu_))} aanbiedingen vergeleken" if cur == "ah" else f"{nm} aanbiedingen deze week: folder week {_wk} ({nlg(len(nu_))} acties)")
        if eind and len(title) <= 50: title += f" t/m {kortdag(eind)}"
        # Losse korte zinnen: page() kort in op een hele zin, zo blijft er zoveel mogelijk van de omschrijving over (was vaak alleen de eerste zin).
        desc = (f"Alle {nlg(len(nu_))} {'Bonusaanbiedingen' if cur == 'ah' else naam_actie} van {'Dirk van den Broek' if cur == 'dirk' else nm} in week {_wk}" + (f", zoals {beste['n']} voor {eur(beste['p'])}" if beste else "") + "."
                + (f" {n_top} daarvan {'is' if n_top == 1 else 'zijn'} de laagste prijs per kilo van alle supermarkten." if n_top else "") + " Per actie zie je of het elders goedkoper is." + f" Prijzen van {DATUM}.")
        h1 = f"{'AH Bonus folder' if cur == 'ah' else nm + ' folder en aanbiedingen'} deze week (week {_wk})"
        if cur == "dirk":  # gezocht wordt vooral "dirk aanbiedingen" / "aanbiedingen dirk"; de volle naam staat in h1 en omschrijving (titel max. 60 tekens)
            title = f"Dirk aanbiedingen deze week: folder week {_wk} ({nlg(len(nu_))} acties)"
            h1 = f"Dirk van den Broek folder en aanbiedingen deze week (week {_wk})"
        if not nu_ and cur != "nettorama":
            # Geen acties (ophalen lukt tijdelijk niet): geen "(0 acties)" in Google, wel eerlijk zeggen wat er aan de hand is.
            title = f"{'AH Bonus' if cur == 'ah' else nm + ' aanbiedingen'} deze week (week {_wk})"
            desc = f"De aanbiedingen van {'Dirk van den Broek' if cur == 'dirk' else nm} konden we tijdelijk niet ophalen. Bekijk de folder op de site van {nm} of vergelijk de gewone prijzen bij ons."
            if OPHAAL_STATUS.get(cur, {}).get("ok"):  # ophalen lukte wel, maar de vorige actieweek is net afgelopen: dan niet "niet ophalen" zeggen
                desc = f"De vorige actieweek van {'Dirk van den Broek' if cur == 'dirk' else nm} is afgelopen; de nieuwe aanbiedingen staan hier zodra ze bekend zijn. Tot dan: de folder op de site van {nm}."
        if cur == "nettorama":
            title = f"Nettorama folder deze week (week {_wk}): alle " + (f"{nlg(len(nu_))} " if nu_ else "") + "aanbiedingen"
            desc = (f"De Nettorama folder van week {_wk} als lijst: {nlg(len(nu_))} aanbiedingen" + (f", zoals {beste['n']} voor {eur(beste['p'])}" if beste else "") + ". Met prijs per kilo en vergeleken met andere supermarkten. Elke week vernieuwd.")
            h1 = f"Nettorama folder en aanbiedingen deze week (week {_wk})"
        lead = (f"<span id=\"cnt\">{nlg(len(nu_))}</span> acties van {esc(nm)}, de grootste korting eerst." + (f" Plus {'1 actie die binnenkort begint' if len(straks) == 1 else nlg(len(straks)) + ' acties die binnenkort beginnen'}." if straks else "")
                + (f" Wij vergelijken elke actie met de andere supermarkten: <b>{n_top}</b> {'is' if n_top == 1 else 'zijn'} de laagste prijs per kilo van allemaal" + (f", bij {n_let} is een vergelijkbaar product zonder actie al goedkoper" if n_let else "") + "." if n_top or n_let else ""))
        if not nu_ and cur != "nettorama":
            lead = f"De acties van {esc(nm)} staan hier normaal elke dag bijgewerkt, met de grootste korting eerst en per actie of het elders goedkoper is." + (f" Wel al bekend: {'1 actie die binnenkort begint' if len(straks) == 1 else nlg(len(straks)) + ' acties die binnenkort beginnen'}." if straks else "")
    else:
        _met = [s_ for s_ in winkels_o if any(o["s"] == s_ for o in nu_)]  # alleen winkels met acties tellen mee
        title = f"Supermarkt aanbiedingen week {datetime.date.fromisoformat(VANDAAG).isocalendar()[1]}: {nlg(len(nu_))} acties bij {len(_met)} winkels"
        desc = f"De aanbiedingen van {', '.join(NAMEN[s] for s in _met[:-1])} en {NAMEN[_met[-1]]} op één plek, de grootste korting eerst. Prijzen van {DATUM}." if len(_met) > 1 else "Supermarktaanbiedingen van deze week."
        h1 = "Alle supermarktaanbiedingen van deze week"
        lead = f"<span id=\"cnt\">{nlg(len(nu_))}</span> acties van {len(_met)} supermarkten. Eerst de beste aanbiedingen, daarna alles met de grootste korting bovenaan."
    cnt = {}
    for o in nu_: cnt[o.get("c") or "Overig"] = cnt.get(o.get("c") or "Overig", 0) + 1
    # De aanbiedingen zijn ingedeeld in de hoofdgroepen (groepen.json), niet in de subcategorieën.
    order = [g for g, _ in GROEPEN if g in cnt] + (["Overig"] if "Overig" in cnt else [])
    icon = dict(GROEPEN)
    zeld = [o for o in nu_ if o.get("fh") and o["fh"][1] == 0]
    sel = ('<label class="catkeus"><span class="sr">Categorie</span><select data-fcsel><option value="">Alle categorieën</option>'
           + (f'<option value="zeld">📅 Lang niet in de aanbieding geweest ({len(zeld)})</option>' if zeld else "")
           + "".join(f'<option value="{esc(c)}">{icon.get(c, "🛒")} {esc(c)} ({cnt[c]})</option>' for c in order) + "</select></label>") if len(order) > 1 else ""
    # De 180 grootste kortingen, plus per categorie de beste 20, zodat elke categorieknop genoeg laat zien (de rest staat in de app;
    # minder kaarten = lichtere pagina op telefoons).
    toon = set(map(id, nu_[:180]))
    for c in order: toon |= set(map(id, [o for o in nu_ if (o.get("c") or "Overig") == c][:20]))
    toon |= set(map(id, zeld[:30]))  # genoeg voor de knop "Lang niet in de aanbieding geweest"
    toon = [o for o in nu_ if id(o) in toon]
    ch, cld = crumbs(*([("Aanbiedingen", "/aanbiedingen/"), (NAMEN[cur], None)] if cur else [("Aanbiedingen", None)]))
    # De beste aanbiedingen (alleen op de pagina met alle winkels): niet de hoogste korting, maar acties die per kilo/liter
    # de laagste prijs van álle supermarkten zijn en niet bijna elke week terugkomen. Per product één, per winkel hooguit 3.
    beste_html = ""
    if not cur:
        _b, _tm, _pw = [], set(), {}
        for o in sorted(nu_, key=lambda o: -o["pct"]):
            if o.get("ds") != "top" or (o.get("c") or "Overig") in ("Overig", "Huishouden", "Verzorging en baby", "Huisdieren") or o["pct"] > .8: continue
            _merk = eerste_woord(o["n"])
            if _merk in _tm: continue
            if o.get("fh") and o["fh"][1] >= o["fh"][0] * .5: continue
            k = o.get("tm") or o["n"].lower()
            if k in _tm or _pw.get(o["s"], 0) >= 3: continue
            _b.append(o); _tm.add(k); _pw[o["s"]] = _pw.get(o["s"], 0) + 1
            if _merk not in HUISMERK_W: _tm.add(_merk)
            if len(_b) == 6: break
        if len(_b) >= 4:
            beste_html = ('<section class="beste"><h2>De beste aanbiedingen van deze week</h2>'
                          '<p class="note" style="margin-top:0">Niet de hoogste korting, maar acties die per kilo of liter de laagste prijs van alle supermarkten zijn, en niet bijna elke week terugkomen.</p>'
                          f'<ul class="offers">{"".join(offer_card(o) for o in _b)}</ul></section><h2>Alle aanbiedingen</h2>')
    if cur == "nettorama":
        beste_html = ('<p class="note kort">Nettorama heeft alleen een folder; wij zetten de acties hier als lijst, met prijs per kilo. Nieuwe folder: vrijdag vanaf 17.00 uur.'
                      + ('' if nu_ else ' <b>De acties van deze week worden nu uitgelezen en staan hier binnenkort.</b>') + '</p>') + beste_html
    if cur and cur != "nettorama" and not nu_:
        _fl = WINKEL_FOLDER.get(cur)
        beste_html = ('<p class="note kort"><b>De aanbiedingen van ' + esc(NAMEN[cur]) + ' konden we de laatste dagen niet ophalen.</b> We werken eraan. '
                      + (f'Bekijk ze zolang <a href="{_fl}" rel="nofollow noopener" target="_blank">op de site van {esc(NAMEN[cur])}</a>, of ' if _fl else 'Je kunt wel ')
                      + 'vergelijk <a href="/goedkoopste-supermarkt/">de gewone prijzen</a> en <a href="/aanbiedingen/">de acties van de andere supermarkten</a>.</p>') + beste_html
    # Aanbiedingen direct in beeld: winkel- en categoriekeuze ingeklapt erboven, uitleg (Nettorama) eronder.
    _uitleg = beste_html if cur == "nettorama" and nu_ else ""
    if _uitleg: beste_html = ""
    # Alle winkels: eerst de supermarkten (2 kolommen), één tik en je ziet direct hun aanbiedingen.
    kies = (f'<p class="anderwinkel"><a href="/aanbiedingen/">‹ Andere supermarkt</a></p>' + sel) if cur else ('<h2>Kies je supermarkt</h2>' + chips_o(cur) + sel)
    body = (kies + beste_html + f'<ul class="offers" id="grid">{"".join(offer_card(o) for o in toon[:OFF_EERST])}</ul>' + (f'<template id="meer">{"".join(offer_card(o) for o in toon[OFF_EERST:])}</template>' if len(toon) > OFF_EERST else "") + _uitleg +
            (f'<h2>Binnenkort in de aanbieding</h2><ul class="offers">{"".join(offer_card(o) for o in straks[:120])}</ul>' if straks else "") +
            '<a class="cta" href="/?v=aanbiedingen">Zoek en filter in alle aanbiedingen</a>'
            '<p class="tiplink"><a href="/nieuwsbrief/">📬 Elke ochtend de beste aanbiedingen in je mail</a></p>'
            '<p class="note">Actieprijzen zoals de supermarkt ze online toont. Bij acties als 1+1 gratis zie je de prijs per stuk als je de actie benut. De prijs aan de kassa is leidend.</p>'
            '<p class="note">Vomar, SPAR en Nettorama zetten hun acties alleen in een folder of per winkel online. <a href="https://www.vomar.nl/folders" rel="nofollow noopener" target="_blank">Vomar-folder</a> · <a href="https://www.nettorama.nl/actiefolder" rel="nofollow noopener" target="_blank">Nettorama-folder</a></p>'
            + OFFJS)
    ld = [cld, {"@context": "https://schema.org", "@type": "CollectionPage", "name": h1, "url": BASE + path, "dateModified": VANDAAG}]
    if not cur and nu_:
        # Veelgestelde vragen op het overzicht, voor zoekvragen als "welke supermarkt heeft de beste aanbiedingen" (Search Console:
        # kwam op een productpagina uit). Alleen tellingen uit de acties zelf: 'beste' = laagste prijs per kilo/liter van alle winkels.
        _DAGN = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
        _wk_ = datetime.date.fromisoformat(VANDAAG).isocalendar()[1]
        _per, _top, _eind = {}, {}, {}
        for o in nu_:
            _per[o["s"]] = _per.get(o["s"], 0) + 1
            if o.get("ds") == "top": _top[o["s"]] = _top.get(o["s"], 0) + 1
            if o.get("t"): _e = _eind.setdefault(o["s"], {}); _wd = datetime.date.fromisoformat(o["t"]).weekday(); _e[_wd] = _e.get(_wd, 0) + 1
        def _rij(d): return sorted(d.items(), key=lambda x: -x[1])
        def _nlg(n): return f"{n:,}".replace(",", ".")
        def _opsom(xs): return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " en " + xs[-1]
        ofaq = []
        if _top:
            _t3 = _rij(_top)[:3]
            ofaq.append(("Welke supermarkt heeft de beste aanbiedingen deze week?", f"Dat hangt af van wat je koopt. Wij kijken per actie of die per kilo of liter de laagste prijs van alle supermarkten is. In week {_wk_} lukt dat het vaakst bij "
                         + _opsom([f"{NAMEN[s]} ({_nlg(n)} acties)" for s, n in _t3]) + f". In totaal zijn {_nlg(sum(_top.values()))} van de {_nlg(len(nu_))} acties de laagste prijs van allemaal. Bij elke actie op deze pagina staat of dat zo is."))
        _m = _rij(_per)
        ofaq.append(("Welke supermarkt heeft de meeste aanbiedingen deze week?", f"In week {_wk_} heeft {NAMEN[_m[0][0]]} de meeste acties ({_nlg(_m[0][1])}), daarna " + _opsom([f"{NAMEN[s]} ({_nlg(n)})" for s, n in _m[1:4]]) + f". Samen zijn het {_nlg(len(nu_))} acties bij {len(_m)} supermarkten."))
        _start = {}
        for s, e in _eind.items(): _start.setdefault(_DAGN[(max(e, key=e.get) + 1) % 7], []).append(NAMEN[s])
        if len(_start) > 1 or (_start and len(next(iter(_start.values()))) > 1):
            ofaq.append(("Wanneer beginnen de nieuwe supermarktaanbiedingen?", "Dat verschilt per supermarkt. Afgaand op de einddatum van de acties van nu beginnen de nieuwe aanbiedingen op "
                         + "; ".join(f"{d} bij {_opsom(sorted(ws))}" for d, ws in sorted(_start.items(), key=lambda x: _DAGN.index(x[0]))) + ". Deze pagina werkt elke ochtend bij."))
        body += faq_html(ofaq); ld.append(faq_ld(ofaq))
    if cur and nu_:
        # Op welke dag beginnen de nieuwe acties? Afgeleid uit de meest voorkomende einddag (de dag erna begint de nieuwe week).
        DAGN = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
        eindd = {}
        for o in nu_:
            if o.get("t"): wd = datetime.date.fromisoformat(o["t"]).weekday(); eindd[wd] = eindd.get(wd, 0) + 1
        nmw = NAMEN[cur]; actie = "Bonus" if cur == "ah" else "aanbiedingen"
        faq = []
        if eindd:
            ed = max(eindd, key=eindd.get)
            faq.append((f"Op welke dag beginnen de nieuwe {nmw} {actie}?", f"De meeste weekacties van {nmw} lopen tot en met {DAGN[ed]}; de nieuwe {actie} beginnen dus op {DAGN[(ed + 1) % 7]}. Deze pagina werkt elke ochtend bij."))
        b_ = max(_eten or nu_, key=lambda o: o["pct"])
        faq.append((f"Wat is de grootste korting bij {nmw} deze week?", f"{b_['n']} voor {eur(b_['p'])}" + (f" in plaats van {eur(b_['was'])}" if b_.get('was') else "") + (f" ({round(b_['pct'] * 100)}% korting)." if b_['pct'] else ".")))
        faq.append((f"Hoeveel aanbiedingen heeft {nmw} deze week?", f"In week {datetime.date.fromisoformat(VANDAAG).isocalendar()[1]} heeft {nmw} {nlg(len(nu_))} acties" + (f", en {'1 actie die binnenkort begint' if len(straks) == 1 else nlg(len(straks)) + ' acties die binnenkort beginnen'}." if straks else ".")))
        if n_top or n_let:
            faq.append((f"Zijn de {nmw} {actie} echt goedkoop?", f"Niet altijd. We vergelijken elke actie met dezelfde soort producten bij de andere supermarkten. Deze week {'is' if n_top == 1 else 'zijn'} {n_top} van de {nlg(len(nu_))} acties de laagste prijs per kilo of liter van alle supermarkten"
                        + (f"; bij {n_let} acties is een vergelijkbaar product zonder actie al goedkoper, ook bij {nmw} zelf." if n_let else ".") + " Dat staat bij elke actie op deze pagina."))
        faq += WINKEL_FAQ.get(cur, [])
        body += faq_html(faq); ld.append(faq_ld(faq))
        if cur in FOLDER_LINK: body += f'<p class="note">De folder zelf bekijken: <a href="{FOLDER_LINK[cur]}" rel="nofollow noopener" target="_blank">folders op de site van {esc(nmw)}</a>.</p>'
        body += f'<p><a class="cta" href="/aanbiedingen/{cur}/volgende-week/">{esc(nmw)} aanbiedingen volgende week bekijken</a></p>'
    if cur:
        vpath = f"/aanbiedingen/{cur}/volgende-week/"; vwk = (datetime.date.fromisoformat(VANDAAG) + datetime.timedelta(days=7)).isocalendar()[1]  # niet "% 52 + 1": 2026 heeft 53 weken, op 21 dec stond er dan "week 1"
        vbeg = min(o["v"] for o in straks) if straks else None
        _vact1 = (f"1 actie die vanaf {kortdag(vbeg)} begint" if len(straks) == 1 else f"{nlg(len(straks))} acties die vanaf {kortdag(vbeg)} beginnen") if straks else ""
        _vnaam = "AH Bonus" if cur == "ah" else f"{NAMEN[cur]} folder"
        # Week van de bekende acties zelf (een actieweek die op zondag begint, hoort bij de week erna). Beginnen ze deze week al
        # (DekaMarkt, Dirk: halverwege de week), dan geen weeknummer: "week 53" klopte dan niet.
        _vw = (datetime.date.fromisoformat(vbeg) + datetime.timedelta(days=1)).isocalendar()[1] if vbeg else vwk
        _vweek = f"Week {vwk}: " if _vw == vwk else ""
        vch, vcld = crumbs(("Aanbiedingen", "/aanbiedingen/"), (NAMEN[cur], path), ("Volgende week", None))
        if straks:
            # Eén actie: enkelvoud ("1 aanbieding", niet "1 aanbiedingen").
            _vaanb = "aanbieding" if len(straks) == 1 else "aanbiedingen"
            vtitle = f"{_vnaam} volgende week: {nlg(len(straks))} {_vaanb} vanaf {kortdag(vbeg)}"
            if len(vtitle) > 60: vtitle = vtitle.replace(f" {_vaanb} vanaf ", " actie vanaf " if len(straks) == 1 else " acties vanaf ")  # Google kort na ± 60 tekens af
            vdesc = (f"De aanbieding van {NAMEN[cur]} die vanaf {kortdag(vbeg)} begint:" if len(straks) == 1 else f"De {nlg(len(straks))} aanbiedingen van {NAMEN[cur]} die vanaf {kortdag(vbeg)} beginnen, de grootste korting eerst, zoals") + f" {straks[0]['n'][:50]} voor {eur(straks[0]['p'])}. Nu al bekijken en op je lijst zetten."
        else:
            vtitle = f"{_vnaam} volgende week (week {vwk}): alle aanbiedingen"
            vdesc = f"De {NAMEN[cur]} aanbiedingen van volgende week (week {vwk}) op een rij, zodra {NAMEN[cur]} ze online zet. Elke ochtend bijgewerkt, met de prijs per kilo en de goedkoopste supermarkt."
        vlijst = sorted(straks, key=lambda o: -o["pct"])
        # Nog niets bekend: laat de beste acties van nu zien (met einddatum), plus uitleg wanneer de nieuwe komen.
        _nog = sorted([o for o in nu_ if o.get("ds") == "top"], key=lambda o: -o["pct"])[:12] or nu_[:12]
        _vwanneer = {"lidl": "Lidl zet de folder van volgende week meestal op donderdag online; de acties gelden vanaf maandag."}.get(cur, "")
        vbody = ((f'<ul class="offers" id="grid">{"".join(offer_card(o) for o in vlijst[:150])}</ul>' if vlijst else
                  f'<p>De aanbiedingen van volgende week staan er nog niet. {esc(_vwanneer or NAMEN[cur] + " zet de nieuwe folder kort voor de nieuwe actieweek online.")} Deze pagina werkt elke ochtend vanzelf bij. ' + (f'Tot die tijd: <a href="{path}">alle {nlg(len(nu_))} aanbiedingen van deze week</a>.</p>' if nu_ else f'Tot die tijd: <a href="{WINKEL_FOLDER.get(cur, path)}" rel="nofollow noopener" target="_blank">de aanbiedingen op de site van {esc(NAMEN[cur])}</a> of <a href="/aanbiedingen/">de acties van alle supermarkten</a>.</p>')
                  + (f'<h2>Nog deze week: de beste {esc(NAMEN[cur])} aanbiedingen</h2><p>{"Deze acties zijn nu de laagste prijs per kilo van alle supermarkten." if _nog[0].get("ds") == "top" else "De grootste kortingen van nu."} Let op de einddatum.</p><ul class="offers">{"".join(offer_card(o) for o in _nog)}</ul>' if _nog else ""))
                 + (f'<p class="note">De folder zelf bekijken: <a href="{FOLDER_LINK[cur]}" rel="nofollow noopener" target="_blank">folders op de site van {esc(NAMEN[cur])}</a>.</p>' if cur in FOLDER_LINK else "")
                 + (f'<p class="note">Acties die bij {esc(NAMEN[cur])} al bekend zijn en binnenkort beginnen. Prijzen kunnen nog wijzigen; elke ochtend bijgewerkt.</p>' if vlijst else "")
                 + f'<p><a href="{path}">{esc(NAMEN[cur])} aanbiedingen van deze week</a> · <a href="/aanbiedingen/">Alle supermarkten</a></p>')
        # Veelgestelde vragen voor zoekvragen als "aldi folder volgende week" en "nieuwe folder dekamarkt": alleen feiten uit WINKEL_FAQ of uit de acties zelf.
        _DAGN = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
        _eindd = {}
        for o in nu_:
            if o.get("t"): _wd = datetime.date.fromisoformat(o["t"]).weekday(); _eindd[_wd] = _eindd.get(_wd, 0) + 1
        _vact = "Bonusaanbiedingen" if cur == "ah" else "aanbiedingen"
        vfaq = [q for q in WINKEL_FAQ.get(cur, []) if "volgende week" in q[0]]
        if not vfaq and _eindd:
            _ed = max(_eindd, key=_eindd.get)
            vfaq.append((f"Wanneer beginnen de {NAMEN[cur]} {_vact} van volgende week?", f"De meeste weekacties van {NAMEN[cur]} lopen nu tot en met {_DAGN[_ed]}; de nieuwe {_vact} beginnen dus op {_DAGN[(_ed + 1) % 7]}. Zodra {NAMEN[cur]} ze online zet, staan ze op deze pagina. Die werkt elke ochtend bij."))
        if straks:
            _vt = max(straks, key=lambda o: o["pct"])
            vfaq.append((f"Hoeveel aanbiedingen heeft {NAMEN[cur]} volgende week?", f"Nu al bekend ({DATUM}): {_vact1}."
                         + (f" De grootste korting: {_vt['n']} voor {eur(_vt['p'])}" + (f" in plaats van {eur(_vt['was'])}" if _vt.get("was") else "") + f" ({round(_vt['pct'] * 100)}% korting)." if _vt.get("pct") else "")))
        else:
            vfaq.append((f"Staan de {NAMEN[cur]} {_vact} van volgende week er al?", f"Nog niet (stand {DATUM}). Zodra {NAMEN[cur]} de nieuwe acties online zet, verschijnen ze hier. Tot die tijd zie je op deze pagina de beste acties van deze week, met de einddatum erbij."))
        vbody += faq_html(vfaq)
        # Omschrijving als er nog niets bekend is: wanneer de nieuwe acties beginnen (zelfde afleiding als de vraag hierboven)
        # en hoeveel acties er nu lopen, i.p.v. alleen "zodra ... online zet" (Bing: "aldi folder volgende week" 106x getoond, 1 klik).
        if not straks:
            _vstart = _DAGN[(max(_eindd, key=_eindd.get) + 1) % 7] if _eindd and not any("volgende week" in q[0] for q in WINKEL_FAQ.get(cur, [])) else ""
            # Titel met de datum waarop de nieuwe acties beginnen (zelfde afleiding als hierboven), zoals bij Aldi als die al bekend zijn
            # (Bing: "jumbo folder volgende week" 113x getoond, 0 klikken; "aldi folder volgende week" met datum in de titel wel klikken).
            if _vstart:
                _vd0 = datetime.date.fromisoformat(VANDAAG) + datetime.timedelta(days=1)
                while _DAGN[_vd0.weekday()] != _vstart: _vd0 += datetime.timedelta(days=1)
                _vt2 = f"{_vnaam} volgende week (week {vwk}): vanaf {kortdag(_vd0.isoformat())}"
                if _vd0.isocalendar()[1] == vwk and len(_vt2) <= 60: vtitle = _vt2
            # Met het woord "folder" (Bing: "jumbo folder volgende week" 57x getoond, 0 klikken; zoekwoorden worden in de omschrijving vet).
            _vd = (((f"Nieuwe {NAMEN[cur]} {_vact} van week {vwk}" + (f" beginnen op {_vstart}" if _vstart else "") + f": hier zodra {NAMEN[cur]} ze online zet.") if cur == "ah" else
                    (f"De nieuwe {NAMEN[cur]} folder van week {vwk}" + (f" begint op {_vstart}" if _vstart else "") + f": alle aanbiedingen hier zodra {NAMEN[cur]} ze online zet."))
                   + (f" Tot dan de {nlg(len(nu_))} acties van deze week, met einddatum." if nu_ else ""))
            if len(_vd) > 160: _vd = _vd.replace(", met einddatum.", ".")
            if len(_vd) > 160: _vd = _vd.replace(": alle aanbiedingen hier zodra ", ": hier zodra ")
            if len(_vd) <= 160: vdesc = _vd
        schrijf(vpath, page(vpath, vtitle, vdesc, vch + f"<h1>{esc(_vnaam)} volgende week</h1><p class=\"lead\">" + (f"{_vweek}{_vact1}" + (", de grootste korting eerst." if len(straks) > 1 else ".") if straks else f"Week {vwk}: de nieuwe acties verschijnen hier zodra {esc(NAMEN[cur])} ze bekendmaakt.") + "</p>" + deel_html(f"{NAMEN[cur]} aanbiedingen volgende week", vpath), vbody, [vcld, faq_ld(vfaq)], actief="/aanbiedingen/"))
        made.append((vpath, "0.7"))
    body += '<h2>Aanbiedingen per product</h2><ul class="links">' + "".join(f'<li><a href="/aanbieding/{s_}/">{n_} aanbieding</a></li>' for s_, n_ in AP_LINKS) + "</ul>" + '<h2>Populaire merken in de aanbieding</h2><ul class="links">' + "".join(f'<li><a href="/aanbieding/{s_}/">{esc(n_)} aanbieding</a></li>' for s_, n_ in AP_MERKEN) + "</ul>" + '<h2>Feestdagen</h2><ul class="links"><li><a href="/sinterklaas/">🎁 Sinterklaas: pepernoten en chocoladeletters</a></li><li><a href="/kerst/">🎄 Kerst: gourmet, wild en bubbels</a></li><li><a href="/oud-en-nieuw/">🎆 Oud en nieuw: oliebollen en champagne</a></li></ul>'
    # Links: van wanneer tot wanneer de acties gelden (afgeleid uit de meest voorkomende einddatum); rechts: delen.
    if cur and eind:
        _van = (datetime.date.fromisoformat(eind) - datetime.timedelta(days=6)).isoformat()
        geldig = f"Geldig {kortdag(_van)} t/m {kortdag(eind)}"
    else: geldig = "Aanbiedingen van deze week"
    rij = f'<div class="geldigrij"><span class="geldig">📅 {esc(geldig)}</span>{deel_html(h1, path)}</div>'
    schrijf(path, page(path, title, desc, ch + f"<h1>{esc(h1)}</h1><p class=\"lead\">{lead}</p>" + rij, body, ld, actief="/aanbiedingen/"))
    made.append((path, "0.8"))
if OFFERS:
    offers_page(None, OFFERS)
    for s in winkels_o: offers_page(s, per_winkel[s])
print(len(winkels_o) + 1, "aanbiedingenpagina's")

# ---------- goedkoopste supermarkt ----------
# Blok met de uitkomst van de eigen lijst van de bezoeker (die rekent de startpagina uit en bewaart hij in de browser).
JOUW = ('<div class="panel" id="jouw" style="margin-top:16px;background:var(--green-soft);border-color:var(--green)"><b>Waar is jouw eigen lijst het goedkoopst?</b> '
        'Dat hangt af van wat jij koopt. <a href="/#lijst">Maak je lijst</a> en we rekenen het voor je uit.</div>'
        '<script>(()=>{const N=' + json.dumps({s_["id"]: NAMEN.get(s_["id"], s_["name"]) for s_ in stores}, ensure_ascii=False) + ';'
        'let n=0,u=null;try{n=(JSON.parse(localStorage.getItem("lijst-v3")||"[]")||[]).length;u=JSON.parse(localStorage.getItem("lijst-uitkomst")||"null")}catch(e){}'
        'const el=document.getElementById("jouw");if(!n||!el)return;const e=v=>"€ "+v.toFixed(2).replace(".",",");'
        'if(u&&u.n===n&&u.top&&u.top.length){const t=u.top[0];el.innerHTML="<b>Jouw eigen lijst ("+n+(n===1?" artikel":" artikelen")+")</b> is het goedkoopst bij <b>"+(N[t.s]||t.s)+"</b>: <span class=\'tag\'><span class=\'e\'>€</span>"+t.sum.toFixed(2).replace(".",",")+"</span>"+(u.top[1]?". Daarna "+(N[u.top[1].s]||u.top[1].s)+" ("+e(u.top[1].sum)+")":"")+". <a href=\'/#lijst\'>Bekijk je lijst</a>"}'
        'else el.innerHTML="<b>Jouw eigen lijst</b> heeft "+n+(n===1?" artikel":" artikelen")+". <a href=\'/#lijst\'>Bekijk waar die het goedkoopst is</a>"})()</script>')
def nm(si): return NAMEN.get(stores[si]["id"], stores[si]["name"])
PAAR_SI = []
if PAK:
    w, l = PAK[0], PAK[-1]
    verschil = l["tot"] - w["tot"]
    title = f"Goedkoopste supermarkt {VANDAAG[:4]}: {nm(w['si'])} (update {MAAND.split()[0]}) – ranglijst {len(PAK)} supermarkten"
    desc = f"We vergeleken {len(PAKTERMEN)} vaste boodschappen bij {len(PAK)} supermarkten. {nm(w['si'])} is het goedkoopst met {eur(w['tot'])}, bij {nm(l['si'])} betaal je {eur(verschil)} meer. Prijzen van {DATUM}."
    trs = "".join(f'<tr{" class=win" if i == 0 else ""}><td><b>{i + 1}. <a href="/supermarkt/{stores[r["si"]]["id"]}/">{esc(nm(r["si"]))}</a></b>{"<span class=sub>" + str(r["mist"]) + " niet gevonden, gerekend met de middenprijs</span>" if r["mist"] else ""}</td><td class="p">{tag(r["tot"])}</td><td class="p">{"" if i == 0 else "+ " + eur(r["tot"] - w["tot"])}<br><span class="unit">{"" if i == 0 else "+" + str(round((r["tot"] / w["tot"] - 1) * 100)) + "%"}</span></td></tr>' for i, r in enumerate(PAK))
    mand = "".join(f"<li>{esc(cap(t))} ({esc(str(q).replace('.', ','))} {esc({'l': 'liter', 'kg': 'kilo', 'st': 'stuks'}[u])})</li>" for t, q, u in PAKKET if t in PAKTERMEN)
    detail = ""
    for r in PAK[:3]:
        detail += f"<h3>{esc(nm(r['si']))}: {eur(r['tot'])}</h3><div class=\"tblwrap\"><table class=\"ptable\"><tbody>" + "".join(f'<tr><td>{esc(cap(t))}</td><td>{"<span class=muted>niet gevonden</span>" if m else esc(p[1])}</td><td class="p">{eur(v)}</td></tr>' for t, v, p, m in r["regels"]) + "</tbody></table></div>"
    faq = [("Welke supermarkt is het goedkoopst?", f"In {MAAND} is {nm(w['si'])} de goedkoopste supermarkt: {len(PAKTERMEN)} vaste boodschappen kosten daar {eur(w['tot'])}. {nm(PAK[1]['si'])} volgt met {eur(PAK[1]['tot'])}."),
           ("Welke supermarkt is het duurst?", f"Van de vergeleken supermarkten is {nm(l['si'])} het duurst: dezelfde boodschappen kosten daar {eur(l['tot'])}, {eur(verschil)} meer dan bij {nm(w['si'])}."),
           ("Hoe wordt dit berekend?", "Voor elke supermarkt zoeken we per boodschap het voordeligste vergelijkbare product en rekenen we met de prijs per kilo, liter of stuk voor een vaste hoeveelheid. Zo vergelijken we precies dezelfde boodschappen. Aanbiedingen die nu lopen tellen mee."),
           ("Hoe vaak wordt dit bijgewerkt?", "Elke dag. De prijzen komen van de webshops van de supermarkten.")]
    # Wat andere (bekende) onderzoeken zeggen, met bron en datum. Handmatig bijhouden als er een nieuwe peiling verschijnt.
    _ANDERE_ONDERZOEKEN = ('<h2>Wat zeggen andere onderzoeken?</h2>'
        '<p>Andere onderzoeken komen soms op een andere winnaar uit. Dat komt vooral door wat er gemeten wordt:</p><ul>'
        '<li><b>Consumentenbond, prijspeiling budgetboodschappen</b> (peildatum 6 mei 2026, 131 producten bij 13 ketens, zonder aanbiedingen): '
        'Dirk en Nettorama het goedkoopst, daarna Vomar en Hoogvliet. <a href="https://www.consumentenbond.nl/voedingstests/prijspeiling-supermarkten" rel="noopener">Bekijk de peiling</a></li>'
        '<li><b>Consumentenbond, groente en fruit</b> (juni en juli 2026, 100 soorten): Nettorama en Dirk het goedkoopst. '
        '<a href="https://www.consumentenbond.nl/voedingstests/prijspeiling-groente-en-fruit" rel="noopener">Bekijk de peiling</a></li>'
        '<li><b>Allesupers, prijsmonitor september 2026</b>: bij huismerken Aldi het goedkoopst, met Dirk vlak erachter; bij A-merken DekaMarkt.</li></ul>'
        f'<p><b>Waarom wij soms iets anders zien:</b> wij rekenen elke dag opnieuw, tellen de aanbiedingen van deze week mee en gebruiken de prijzen uit de webwinkels. '
        f'Nettorama staat niet in onze vergelijking, omdat die keten zijn prijzen niet online zet. Peilingen in de winkel gebeuren één keer per jaar of per maand en zonder aanbiedingen. '
        f'Allemaal laten ze hetzelfde zien: de discounters en Dirk zijn bijna altijd goedkoper dan Albert Heijn en Jumbo, maar per product wisselt het. '
        f'<a href="/">Vergelijk daarom je eigen boodschappenlijst</a>.</p>')
    faq.append(("Waarom zegt de Consumentenbond iets anders?", "De Consumentenbond peilt een paar keer per jaar budgetproducten in de winkel, zonder aanbiedingen, en neemt ook Nettorama mee. Wij rekenen elke dag met de webwinkelprijzen inclusief de aanbiedingen van deze week. Daardoor kan de nummer één verschillen, maar de grote lijn is gelijk: Dirk en de discounters zijn meestal goedkoper dan Albert Heijn en Jumbo."))
    ch, cld = crumbs(("Goedkoopste supermarkt", None))
    head = ch + f"<h1>De goedkoopste supermarkt van {MAAND}</h1><p class=\"lead\">Een vast mandje van {len(PAKTERMEN)} producten kost bij <b>{esc(nm(w['si']))}</b> het minst: {eur(w['tot'])}. Bij {esc(nm(l['si']))} betaal je {eur(verschil)} meer.</p>" + JOUW
    # Waarom bovenaan: per product welke winkel het goedkoopst is (zuiver uitgerekend, niemand betaalt voor een plek).
    _wins = {}
    for i_, t_ in enumerate(PAKTERMEN):
        vv = [(r["regels"][i_][1], r["si"]) for r in PAK]; mn = min(v for v, _ in vv)
        for v, si_ in vv:
            if v <= mn + .004: _wins[si_] = _wins.get(si_, 0) + 1
    _waarom_html = (f'<div class="panel"><p style="margin:0"><b>Waarom staat {esc(nm(w["si"]))} bovenaan?</b> Puur uitgerekend: het hele mandje is daar het goedkoopst. '
                    f'Bij {_wins.get(w["si"], 0)} van de {len(PAKTERMEN)} producten is {esc(nm(w["si"]))} zelf de goedkoopste winkel. '
                    'Geen enkele supermarkt betaalt voor een plek. <a href="/zo-vergelijken-wij/">Zo vergelijken wij</a></p>'
                    '<p style="margin:8px 0 0">Elke week lichten we één supermarkt uit, op vaste volgorde: <a href="/supermarkt-van-de-week/">supermarkt van de week</a>.</p></div>'
                    '<p class="note">Laat je je boodschappen bezorgen? <a href="/online-boodschappen/">Vergelijk de online supermarkten, inclusief Picnic en Crisp</a>.</p>')
    # Onderlinge vergelijkingen voor alle supermarkten waarvan (bijna) het hele mandje online staat.
    # Vaste volgorde voor de adressen (/vergelijk-supermarkten/ah-of-jumbo/): niet de prijsvolgorde, anders verandert het adres
    # zodra de goedkoopste wisselt en geeft het oude adres in Google een foutpagina. Wie goedkoper is, staat in de pagina zelf.
    _PAAR_VOLGORDE = ["ah", "jumbo", "lidl", "aldi", "plus", "dirk", "hoogvliet", "dekamarkt", "vomar", "spar", "poiesz"]
    PAAR_SI = sorted([r["si"] for r in PAK if r["mist"] <= 2], key=lambda si: (_PAAR_VOLGORDE.index(stores[si]["id"]) if stores[si]["id"] in _PAAR_VOLGORDE else 99, stores[si]["id"]))
    _buiten = [NAMEN.get(x, x) for x in ACTIEF if x not in {stores[r_['si']]['id'] for r_ in PAK} and x not in BIO_WINKELS]
    _bio = [NAMEN.get(x, x) for x in ACTIEF if x in BIO_WINKELS]
    _noot_pak = (f'<p class="note">Bijgewerkt op {DATUM}, elke dag opnieuw berekend.' + (f' Niet in de ranglijst omdat te weinig van deze boodschappen online staan: {esc(", ".join(_buiten))}.' if _buiten else '')
                 + (f' {esc(" en ".join(_bio))} staat er bewust niet in: die verkoopt alleen biologische producten, en dat is geen eerlijke vergelijking met gewone supermarkten. ' + " · ".join(f'<a href="/supermarkt/{x}/">Meer over {esc(NAMEN.get(x, x))}</a>' for x in ACTIEF if x in BIO_WINKELS) if _bio else '') + '</p>')
    paren = [(a, b) for a, b in itertools.combinations(PAAR_SI, 2)]
    body = (f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Supermarkt</th><th style="text-align:right">Totaal</th><th style="text-align:right">Verschil</th></tr></thead><tbody>{trs}</tbody></table></div>'
            + _noot_pak
            + _waarom_html +
            f'<h2>Wat zit er in het vaste boodschappenmandje?</h2><p class="note">Dit mandje is voor iedereen hetzelfde en staat los van je eigen lijst.</p><ul class="links">{mand}</ul><h2>Zo is het opgebouwd</h2>{detail}'
            + _ANDERE_ONDERZOEKEN
            + '<h2>Twee supermarkten vergelijken</h2><ul class="links">' + "".join(f'<li><a href="/vergelijk-supermarkten/{stores[a]["id"]}-of-{stores[b]["id"]}/">{esc(nm(a))} of {esc(nm(b))}?</a></li>' for a, b in paren) + "</ul>"
            + faq_html(faq) + '<a class="cta" href="/">Bereken het voor je eigen lijst</a>')
    if os.path.exists(os.path.join(ROOT, "data", "supermarkten-steden.json")): body += '<p><b>Per stad:</b> <a href="/goedkoopste-supermarkt-in/">bekijk de goedkoopste supermarkt in jouw stad</a>, van Rijssen en Enschede tot Amsterdam.</p>'
    _rl = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Goedkoopste supermarkt van {MAAND}", "description": desc, "numberOfItems": len(PAK),
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": nm(r["si"]), "url": f"{BASE}/supermarkt/{stores[r['si']]['id']}/"} for i, r in enumerate(PAK)]}
    _ds = {"@context": "https://schema.org", "@type": "Dataset", "name": f"Ranglijst goedkoopste supermarkt Nederland ({MAAND})",
           "description": f"Dagelijkse berekening van een vast mandje van {len(PAKTERMEN)} basisboodschappen bij {len(PAK)} Nederlandse supermarkten, met de actuele prijzen uit de webwinkels.",
           "url": f"{BASE}/goedkoopste-supermarkt/", "dateModified": VANDAAG, "temporalCoverage": VANDAAG, "spatialCoverage": "Nederland", "inLanguage": "nl-NL",
           "creator": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/"}, "isAccessibleForFree": True,
           "license": f"{BASE}/gebruiksvoorwaarden/", "variableMeasured": "Totaalprijs van het vaste boodschappenmandje in euro"}
    schrijf("/goedkoopste-supermarkt/", page("/goedkoopste-supermarkt/", title, desc, head, body, [cld, _rl, _ds, faq_ld(faq)], actief="/goedkoopste-supermarkt/", og_title=f"De goedkoopste supermarkt van {MAAND}"))
    made.append(("/goedkoopste-supermarkt/", "0.9"))
    # ---------- Online boodschappen vergelijken: prijsniveau + bezorgopties (data/online-bezorgen.json, handmatig bijhouden) ----------
    try:
        _ob = json.load(open(os.path.join(ROOT, "data", "online-bezorgen.json")))
        _pak_id = {stores[r_["si"]]["id"]: r_ for r_ in PAK if r_["mist"] <= 2}
        _ah = _pak_id.get("ah")
        _MAND = 75.0
        _MND = ['januari','februari','maart','april','mei','juni','juli','augustus','september','oktober','november','december']
        _rijen = []
        for w_ in _ob["winkels"]:
            fac, bron = None, ""
            if w_.get("id") and w_["id"] in _pak_id and _ah:
                fac, bron = _pak_id[w_["id"]]["tot"] / _ah["tot"], f"onze dagelijkse vergelijking van {DATUM}"
            elif w_.get("prijsfactor"):
                fac, bron = w_["prijsfactor"], w_.get("prijsbron", "")
            lo, hi = w_["kosten_bij75"]
            _rijen.append(dict(w_, fac=fac, bron=bron, tot_lo=(_MAND * fac + lo) if fac else None,
                               tot_hi=(_MAND * fac + hi) if (fac and hi is not None) else None))
        _met = sorted([r_ for r_ in _rijen if r_["tot_lo"] is not None], key=lambda r_: r_["tot_lo"])
        _zonder = [r_ for r_ in _rijen if r_["tot_lo"] is None]
        _alle = _met + _zonder
        def _bedr(r_):
            if r_["tot_hi"] is None: return f"vanaf {eur(r_['tot_lo'])}"
            if abs(r_["tot_hi"] - r_["tot_lo"]) < .005: return eur(r_["tot_lo"])
            return f"{eur(r_['tot_lo'])} – {eur(r_['tot_hi'])}"
        def _pct(f): p_ = round((f - 1) * 100); return "even duur als Albert Heijn" if p_ == 0 else (f"{-p_}% goedkoper dan Albert Heijn" if p_ < 0 else f"{p_}% duurder dan Albert Heijn")
        def _slug(n): return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
        _w = _met[0] if _met else None
        globals()['ONLINE_WIN'] = _w['naam'] if _w else ''
        _gc = datetime.date.fromisoformat(_ob["gecontroleerd"]); _gcs = f"{_gc.day} {_MND[_gc.month - 1]} {_gc.year}"
        # Winkelen in de winkel: de goedkoopste supermarkt uit de ranglijst, omgerekend naar dezelfde boodschappen
        _beste_w = PAK[0] if PAK else None
        _winkel_txt = ""
        if _beste_w and _ah and _w:
            _bw = _MAND * _beste_w["tot"] / _ah["tot"]
            _winkel_txt = (f'<p>Dezelfde boodschappen die bij Albert Heijn € 75 kosten, kosten bij <b>{esc(nm(_beste_w["si"]))}</b>, de goedkoopste supermarkt van dit moment, <b>{eur(_bw)}</b>. '
                           f'Dat is {eur(_w["tot_lo"] - _bw)} minder dan de voordeligste bezorgoptie ({esc(_w["naam"])}). '
                           + ('Per jaar, bij één keer per week boodschappen, scheelt dat ongeveer ' + eur((_w["tot_lo"] - _bw) * 52) + '. ' if _w["tot_lo"] > _bw else '')
                           + 'Reken wel je eigen reiskosten en tijd mee: met de auto naar een verre winkel kan het voordeel verdwijnen.</p>')
        path = "/online-boodschappen/"
        # 1. Ranglijst € 75 bezorgd
        _trs = "".join(
            f'<tr{" class=win" if i == 0 else ""}><td><b>{i + 1}. <a href="#{_slug(r_["naam"])}">{esc(r_["naam"])}</a></b><span class=sub>{esc(_pct(r_["fac"]))}'
            + (" (schatting)" if not r_.get("id") else "") + f' · bezorgen {esc("gratis" if r_["kosten_bij75"][0] == 0 else ("vanaf " + eur(r_["kosten_bij75"][0])) if r_["kosten_bij75"][1] != r_["kosten_bij75"][0] else eur(r_["kosten_bij75"][0]))}</span></td>'
            f'<td style="text-align:right"><b>{_bedr(r_)}</b></td></tr>' for i, r_ in enumerate(_met))
        _trs += "".join(f'<tr><td><b><a href="#{_slug(r_["naam"])}">{esc(r_["naam"])}</a></b><span class=sub>{esc(r_.get("noot", "geen prijsgegevens"))}</span></td><td style="text-align:right">–</td></tr>' for r_ in _zonder)
        # 2. Grote vergelijkingstabel
        def _c(t): return f"<td>{esc(t) if t else '<span class=muted>–</span>'}</td>"
        _vgl = ('<div class="tblwrap"><table class="ptable vglt"><thead><tr><th>Supermarkt</th><th>Bezorgkosten</th><th>Minimaal</th><th>Gratis bezorgen</th><th>Abonnement</th><th>Ophalen</th><th>Waar</th></tr></thead><tbody>'
                + "".join(f'<tr><td><b><a href="#{_slug(r_["naam"])}">{esc(r_["naam"])}</a></b><span class=sub>{esc(r_["type"])}</span></td>' + _c(r_["kosten"]) + f'<td>€ {r_["minimum"]}</td>' + _c(r_.get("gratis"))
                          + _c("Gratis bezorgen, geen abonnement nodig" if r_.get("abo_maand") == 0 else (f'vanaf {eur(r_["abo_maand"])} p/m' if r_.get("abo_maand") else ("Ja" if r_.get("abo") and "proef" not in r_["abo"] else ("Alleen bij proefwinkels" if r_.get("abo") else ""))))
                          + _c(r_.get("ophalen")) + _c(r_.get("gebied")) + "</tr>" for r_ in _alle) + "</tbody></table></div>")
        # 3. Snelheid
        _snel = '<ul>' + "".join(f'<li><b>{esc(r_["naam"])}:</b> {esc(r_["snel"])}' + (f' {esc(r_["tijdvak"])}.' if r_.get("tijdvak") else "") + '</li>' for r_ in _alle if r_.get("snel")) + '</ul>'
        _express = [r_ for r_ in _alle if r_.get("express")]
        # 4. Rekenhulp (draait in de browser; geen gegevens naar de server)
        _rk = [{"n": r_["naam"], "f": round(r_["fac"], 4), "lo": r_["kosten_bij75"][0], "hi": r_["kosten_bij75"][1], "min": r_["minimum"],
                "abo": r_.get("abo_maand"), "plus": r_["naam"] == "PLUS", "crisp": False} for r_ in _met]
        _calc = ('<div class="panel" id="rekenhulp"><h3 style="margin-top:0">Rekenhulp: wat kost bezorgen jou per maand?</h3>'
                 '<p style="margin:0 0 8px"><label>Bedrag per bestelling (bij Albert Heijn): <b>€ <span id="rkb">75</span></b><br><input type="range" id="rkbi" min="25" max="200" step="5" value="75" style="width:100%"></label></p>'
                 '<p style="margin:0 0 8px"><label>Aantal bestellingen per maand: <b><span id="rkn">4</span></b><br><input type="range" id="rkni" min="1" max="12" step="1" value="4" style="width:100%"></label></p>'
                 '<div class="tblwrap"><table class="ptable"><thead><tr><th>Supermarkt</th><th style="text-align:right">Per maand</th></tr></thead><tbody id="rkt"></tbody></table></div>'
                 '<p class="note" style="margin-bottom:0">Boodschappen plus bezorgkosten, bij het goedkoopste bezorgmoment. Met een abonnement rekenen we het abonnement mee als dat goedkoper uitkomt. Onder het minimumbedrag kun je niet bestellen.</p></div>'
                 '<script>(()=>{const D=' + json.dumps(_rk, ensure_ascii=False) + ';'
                 'const e=v=>"€ "+v.toFixed(2).replace(".",","),b=document.getElementById("rkbi"),n=document.getElementById("rkni"),t=document.getElementById("rkt");'
                 'const plus=x=>x>130?3.95:x>=90?4.95:x>=50?5.95:7.90;'
                 'function r(){const B=+b.value,N=+n.value;document.getElementById("rkb").textContent=B;document.getElementById("rkn").textContent=N;'
                 'const L=D.map(d=>{const w=B*d.f;if(w<d.min)return{n:d.n,x:null,s:"onder minimum (€ "+d.min+")"};'
                 'const k=d.plus?plus(w):d.lo;let m=N*(w+k),s="los bezorgen";if(d.abo!==null&&d.abo>0&&N*w+d.abo<m){m=N*w+d.abo;s="met abonnement"}if(d.abo===0)s="gratis bezorgd";return{n:d.n,x:m,s}});'
                 'L.sort((a,c)=>(a.x===null)-(c.x===null)||a.x-c.x);'
                 't.innerHTML=L.map((l,i)=>"<tr"+(i===0&&l.x!==null?" class=win":"")+"><td><b>"+l.n+"</b><span class=sub>"+l.s+"</span></td><td style=\'text-align:right\'><b>"+(l.x===null?"–":e(l.x))+"</b></td></tr>").join("")}'
                 'b.oninput=r;n.oninput=r;r()})()</script>')
        # 5. Kaart per supermarkt
        def _kaart(r_):
            mn = f'€ {r_["minimum"]}' + (f' ({esc(r_["minimum_noot"])})' if r_.get("minimum_noot") else "")
            li = [("Soort", r_["type"]), ("Bezorgkosten", r_["kosten"]), ("Minimaal bestellen", None), ("Gratis bezorgen", r_.get("gratis")), ("Bezorgabonnement", r_.get("abo")),
                  ("Hoe snel", r_.get("snel")), ("Tijdvak", r_.get("tijdvak")), ("Bezorgdagen", r_.get("dagen")), ("Snelle bezorging", r_.get("express")),
                  ("Zelf ophalen", r_.get("ophalen")), ("Bezorggebied", r_.get("gebied")), ("Betalen", r_.get("betalen")), ("Wijzigen", r_.get("wijzigen")),
                  ("Prijsniveau", (_pct(r_["fac"]) + f' (bron: {r_["bron"]})') if r_["fac"] else "Geen onafhankelijke prijsmeting"), ("Goed om te weten", r_.get("extra"))]
            h = "".join(f'<li><b>{k}:</b> {mn if v is None and k == "Minimaal bestellen" else esc(v)}</li>' for k, v in li if v or k == "Minimaal bestellen")
            lk = f'<a href="{esc(r_["link"])}" rel="noopener">Bezorginformatie van {esc(r_["naam"])}</a>' + (f' · <a href="{esc(r_["link_abo"])}" rel="noopener">Abonnement</a>' if r_.get("link_abo") else "")
            return f'<div class="panel" id="{_slug(r_["naam"])}"><h3 style="margin-top:0">{esc(r_["naam"])}</h3><ul>{h}</ul><p style="margin:0">{lk}</p></div>'
        _abos = [r_ for r_ in _alle if r_.get("abo") and r_.get("abo_maand") != 0 and "proef" not in r_.get("abo", "") and "Weekbox" not in r_.get("abo", "")]
        title = f"Online boodschappen vergelijken: wie bezorgt het goedkoopst? ({MAAND})"
        desc = ("Albert Heijn, Jumbo, PLUS, Hoogvliet, Picnic en Crisp vergeleken: bezorgkosten, minimumbedrag, abonnementen, bezorgtijden en prijsniveau. "
                + (f"€ 75 aan boodschappen bezorgd: nu het voordeligst bij {_w['naam']}." if _w else ""))
        ch, cld = crumbs(("Goedkoopste supermarkt", "/goedkoopste-supermarkt/"), ("Online boodschappen", None))
        head = (ch + "<h1>Online boodschappen vergelijken: wie bezorgt het goedkoopst?</h1>"
                "<p class=\"lead\">Bij online boodschappen tellen twee dingen: <b>de prijs van de producten</b> én <b>de bezorgkosten</b>. "
                "Gratis bezorging betekent niet dat je het minst betaalt. Wij tellen het voor je bij elkaar op, voor alle supermarkten die in Nederland thuisbezorgen.</p>"
                + (f'<div class="panel" style="background:var(--green-soft);border-color:var(--green)"><b>Kort antwoord ({MAAND}):</b> voor € 75 aan weekboodschappen ben je bezorgd het goedkoopst uit bij <b>{esc(_w["naam"])}</b> ({_bedr(_w)}). '
                   'Het laagste minimumbedrag heeft PLUS (€ 25). Alleen Picnic bezorgt altijd gratis. Wil je het minst betalen? Dan ga je zelf naar een discounter. '
                   '<a href="#rekenhulp">Reken het uit voor jouw bestelling</a></div>' if _w else ""))
        toc = ('<nav class="panel" aria-label="Inhoud"><b>Op deze pagina</b><ol style="margin:6px 0 0">'
               '<li><a href="#ranglijst">Wat kost € 75 aan boodschappen, bezorgd?</a></li><li><a href="#rekenhulp">Rekenhulp per maand</a></li>'
               '<li><a href="#vergelijking">Alle bezorgopties naast elkaar</a></li><li><a href="#abonnementen">Bezorgabonnementen</a></li>'
               '<li><a href="#snelheid">Hoe snel bezorgen ze?</a></li><li><a href="#per-supermarkt">Alles per supermarkt</a></li>'
               '<li><a href="#zelf-halen">Bezorgen of zelf naar de winkel?</a></li><li><a href="#tips">Zo bespaar je</a></li><li><a href="#per-stad">Bezorgen in jouw stad</a></li><li><a href="#methode">Zo rekenen wij</a></li></ol></nav>')
        body = (toc
                + '<h2 id="ranglijst">Wat kost € 75 aan weekboodschappen, bezorgd?</h2>'
                '<p>We nemen boodschappen die bij Albert Heijn € 75 kosten en rekenen uit wat je bij elke supermarkt betaalt, <b>inclusief bezorgkosten</b>. '
                'Waar de bezorgkosten per moment verschillen, zie je het goedkoopste en het duurste moment.</p>'
                f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Supermarkt</th><th style="text-align:right">Totaal bezorgd</th></tr></thead><tbody>{_trs}</tbody></table></div>'
                f'<p class="note">Prijzen bijgewerkt op {DATUM}, bezorgopties gecontroleerd op {_gcs}. <a href="#methode">Zo rekenen wij</a>.</p>'
                + _calc
                + '''<aside class="panel adtegel" aria-label="Advertentie"><p class="adlabel">Advertentie</p><b class="adkop">Boodschappen online bestellen en gratis thuisbezorgd</b><p>Vanaf € 45, zonder abonnement. Je bestelt in een app met ook recepten voor het hele gezin. In de app zie je of ze bij jou bezorgen.</p><a class="btn" href="https://www.awin1.com/cread.php?awinmid=102995&amp;awinaffid=3152283&amp;clickref=boodschappenvergelijk-online" target="_blank" rel="sponsored noopener" data-bestel="advertentie">Bekijken →</a><p class="note">Bestel je via deze link, dan krijgen wij een vergoeding. Jij betaalt niets extra.</p><p class="admeer"><a href="/boodschappen-thuisbezorgd/">Ook bekijken: streekboxen en maaltijdboxen</a></p></aside>'''
                + '<h2 id="vergelijking">Alle bezorgopties naast elkaar</h2><p>Bezorgkosten, minimumbedrag, gratis bezorging, abonnementen, ophalen en bezorggebied in één overzicht. Op je telefoon kun je de tabel opzij schuiven.</p>' + _vgl
                + '<div class="panel"><p style="margin:0"><b>Lidl, Aldi, Dirk, Vomar, DekaMarkt en Nettorama</b> bezorgen geen boodschappen aan huis. '
                'Juist bij die supermarkten ben je vaak het goedkoopst uit: <a href="/goedkoopste-supermarkt/">bekijk de goedkoopste supermarkt</a>.</p></div>'
                + '<h2 id="abonnementen">Bezorgabonnementen: wanneer zijn ze de moeite waard?</h2>'
                '<p>Bestel je vaak? Dan betaal je met een bezorgabonnement een vast bedrag per maand, in plaats van bezorgkosten per keer. '
                'Albert Heijn zegt dat een Bezorgbundel al voordeliger is vanaf 2 bestellingen per maand.</p><ul>'
                + "".join(f'<li><b>{esc(r_["naam"])}:</b> {esc(r_["abo"])}' + (f' <a href="{esc(r_["link_abo"])}" rel="noopener">Bekijk</a>' if r_.get("link_abo") else "") + '</li>' for r_ in _abos)
                + '<li><b>Picnic:</b> geen abonnement nodig, bezorgen is altijd gratis.</li></ul>'
                '<p><b>Rekenvoorbeeld Albert Heijn:</b> bestel je 4 keer per maand en betaal je per keer € 4,95, dan kost bezorgen € 19,80 per maand. '
                'Met de Buurt Bezorgbundel (€ 7,99 per maand) bespaar je dan bijna € 12 per maand, mits een buurtmoment je uitkomt. Let op: een jaarbundel kun je in het eerste jaar niet opzeggen.</p>'
                + '<h2 id="snelheid">Hoe snel bezorgen ze?</h2>' + _snel
                + (('<p><b>Vandaag nog nodig?</b> ' + " ".join(esc(r_["express"]) + "." for r_ in _express) + ' Snelle bezorging is wel duurder.</p>') if _express else "")
                + '<h2 id="per-supermarkt">Alles per supermarkt</h2>' + "".join(_kaart(r_) for r_ in _alle)
                + '<h2 id="zelf-halen">Bezorgen of zelf naar de winkel?</h2>' + _winkel_txt
                + '<p>Bezorgen is vooral handig als je weinig tijd hebt, geen auto hebt, slecht ter been bent of zware boodschappen (water, frisdrank, wasmiddel) wilt laten brengen. '
                'Een tussenvorm is <b>zelf ophalen</b>: bij Albert Heijn (€ 1,95) en Jumbo kan dat bij een Pick Up Point al vanaf € 25, en bij PLUS in de winkel voor € 2,50.</p>'
                + '<h2 id="tips">Zo bespaar je op online boodschappen</h2><ol>'
                '<li><b>Kies het goedkoopste bezorgmoment.</b> Bij Albert Heijn en Jumbo verschilt de prijs per moment; doordeweeks overdag is vaak goedkoper.</li>'
                '<li><b>Bestel minder vaak, maar meer tegelijk.</b> Eén bestelling per week kost de helft van twee.</li>'
                '<li><b>Bestel je elke week?</b> Reken uit of een bezorgabonnement voordeliger is. Gebruik de <a href="#rekenhulp">rekenhulp</a>.</li>'
                '<li><b>Let op het minimumbedrag.</b> Bij PLUS betaal je onder € 50 extra servicekosten (€ 1,95).</li>'
                '<li><b>Gebruik acties met gratis bezorging.</b> Albert Heijn en PLUS hebben regelmatig producten waarmee je bezorging gratis krijgt.</li>'
                '<li><b>Combineer.</b> Laat het zware en de houdbare producten bezorgen en haal vers bij de goedkoopste supermarkt in de buurt.</li>'
                '<li><b>Check de aanbiedingen.</b> Online gelden meestal dezelfde acties als in de winkel: <a href="/aanbiedingen/">bekijk alle aanbiedingen van deze week</a>.</li>'
                '<li><b>Bestel alles wat bijna op is in één keer.</b> Zo haal je sneller het minimumbedrag en betaal je maar één keer bezorgkosten. <a href="/voorraad-bijhouden/">Houd je voorraad bij</a> en zet wat bijna op is in één tik op je lijst.</li>'
                '<li><b>Vergelijk je eigen lijst.</b> Wat het goedkoopst is, hangt af van wat jij koopt: <a href="/">vergelijk je boodschappenlijst</a>.</li></ol>'
                + '<h2 id="per-stad">Bezorgen in jouw stad</h2><p>Of een supermarkt bij je bezorgt, hangt af van je postcode. Waar ze bezorgen:</p><ul>'
                + "".join(f'<li><b>{esc(r_["naam"])}:</b> {esc(r_["gebied"])}</li>' for r_ in _alle if r_.get("gebied")) + '</ul>'
                '<p>Ga je liever zelf? Kijk welke supermarkt het goedkoopst is in jouw stad:</p><p>'
                + " · ".join(f'<a href="/goedkoopste-supermarkt-in/{slug(n_)}/">{esc(n_)}</a>' for n_ in ["Amsterdam", "Rotterdam", "Den Haag", "Utrecht", "Eindhoven", "Groningen", "Tilburg", "Almere", "Breda", "Nijmegen", "Enschede", "Zwolle"]
                             if any(x["naam"] == n_ for x in json.load(open(os.path.join(ROOT, "scripts", "steden.json")))))
                + ' · <a href="/goedkoopste-supermarkt-in/">alle steden</a></p>'
                + '<h2 id="methode">Zo rekenen wij</h2><ul>'
                f'<li><b>Prijsniveau Albert Heijn, Jumbo, PLUS en Hoogvliet:</b> uit onze eigen dagelijkse vergelijking van een vast boodschappenmandje ({DATUM}). Hun online prijzen zijn gelijk aan die in de webwinkel. <a href="/zo-vergelijken-wij/">Meer over onze methode</a>.</li>'
                '<li><b>Picnic:</b> zet zijn prijzen alleen in de app, na inloggen. We gebruiken daarom de prijspeiling van de Consumentenbond (6 mei 2026: Picnic 5% duurder dan Albert Heijn). Dat is een schatting.</li>'
                '<li><b>Crisp:</b> er is geen onafhankelijke prijsmeting, en de prijzen staan alleen in de app. Daarom staat Crisp wel in het overzicht, maar niet in de ranglijst.</li>'
                f'<li><b>Bezorgkosten, minimumbedragen en abonnementen:</b> van de websites en voorwaarden van de supermarkten, gecontroleerd op {_gcs}. Supermarkten passen ze soms aan; de bedragen die je bij het bestellen ziet, gelden.</li>'
                '<li>De volgorde van de ranglijst is niet te koop. Het blok met ‘Advertentie’ is een betaalde link van een online supermarkt die ook in dit overzicht staat; dat verandert niets aan de berekening.</li></ul>'
                '<p><b>Bronnen:</b> <a href="https://www.ah.nl/klantenservice/online-bestellen/bezorging" rel="noopener">Albert Heijn bezorging</a> · <a href="https://www.ah.nl/bezorgbundel" rel="noopener">AH Bezorgbundel</a> · '
                '<a href="https://jumbo.com/dam/boodschappen-bestellen/bezorgeloos/Algemene-voorwaarden-bezorgabonnementen-2026.pdf" rel="noopener">Jumbo voorwaarden bezorgabonnementen</a> · '
                '<a href="https://www.plus.nl/info-bezorgen" rel="noopener">PLUS bezorgen</a> · <a href="https://www.consumentenbond.nl/prijsvergelijking/prijspeiling-supermarkten" rel="noopener">Consumentenbond prijspeiling</a></p>'
                '<a class="cta" href="/">Vergelijk je eigen boodschappenlijst</a>')
        faq = [("Welke online supermarkt is het goedkoopst?", (f"Voor € 75 aan weekboodschappen betaal je nu het minst bij {_w['naam']}: {_bedr(_w)}, inclusief bezorgkosten. " if _w else "")
                + "Dat hangt af van het bezorgmoment, hoe vaak je bestelt en wat je koopt. Bij Picnic is bezorgen gratis, maar zijn de producten gemiddeld iets duurder."),
               ("Welke supermarkt bezorgt gratis?", "Picnic bezorgt altijd gratis, vanaf € 45. Crisp bezorgt gratis vanaf € 100 (vaak al vanaf € 80). Bij Albert Heijn en Jumbo bezorg je zonder losse kosten met een bezorgabonnement. PLUS bezorgt je eerste bestelling gratis."),
               ("Wat is het minimale bestelbedrag?", "PLUS € 25, Crisp € 40, Picnic € 45, Albert Heijn en Jumbo € 50, Hoogvliet € 60. Ophalen bij een Pick Up Point kan bij Albert Heijn en Jumbo al vanaf € 25."),
               ("Wat kost bezorgen bij Albert Heijn?", "Tussen € 1,95 en € 7,95, afhankelijk van het bezorgmoment. Ophalen bij een Pick Up Point kost € 1,95. Met de Buurt Bezorgbundel (€ 7,99 per maand bij een jaarbundel) betaal je geen losse bezorgkosten."),
               ("Wat kost bezorgen bij PLUS?", "Hoe meer je bestelt, hoe minder: € 3,95 boven € 130, € 4,95 tussen € 90 en € 130, € 5,95 tussen € 50 en € 90 en € 7,90 tussen € 25 en € 50 (inclusief € 1,95 servicekosten). PLUS Express binnen ongeveer 2 uur kost € 8,50."),
               ("Is Picnic duurder dan Albert Heijn?", "Volgens de prijspeiling van de Consumentenbond van 6 mei 2026 is Picnic voor budgetboodschappen ongeveer 5% duurder dan Albert Heijn. Omdat bezorgen bij Picnic gratis is, kan het totaal toch voordeliger uitvallen."),
               ("Is een bezorgabonnement de moeite waard?", "Meestal vanaf 2 tot 3 bestellingen per maand. Let op de looptijd: een jaarabonnement kun je bij Albert Heijn en Jumbo in de eerste looptijd niet opzeggen."),
               ("Welke supermarkt bezorgt het snelst?", "PLUS Express bezorgt binnen ongeveer 2 uur (€ 8,50). Bij Albert Heijn heb je je boodschappen de volgende ochtend als je vóór 12.00 uur bestelt. Crisp en Picnic bezorgen meestal de volgende dag."),
               ("Waarom staan Picnic en Crisp niet in de gewone prijsvergelijking?", "Picnic en Crisp tonen hun prijzen alleen in hun eigen app, na inloggen. Zonder openbare prijzen kunnen we ze niet per product vergelijken. Op deze pagina vergelijken we ze wel op bezorgkosten en, voor Picnic, op prijsniveau volgens de Consumentenbond."),
               ("Welke supermarkten bezorgen niet?", "Lidl, Aldi, Dirk, Vomar, DekaMarkt en Nettorama bezorgen geen boodschappen aan huis. Juist daar ben je vaak het goedkoopst uit als je zelf gaat.")]
        body += faq_html(faq)
        ld = [cld, faq_ld(faq),
              {"@context": "https://schema.org", "@type": "Article", "headline": "Online boodschappen vergelijken: wie bezorgt het goedkoopst?", "description": desc,
               "url": BASE + path, "datePublished": "2026-12-14", "dateModified": VANDAAG, "inLanguage": "nl-NL", "author": {"@type": "Person", "name": "Erik Beltman"},
               "publisher": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/"}, "mainEntityOfPage": BASE + path},
              {"@context": "https://schema.org", "@type": "ItemList", "name": "Online supermarkten: € 75 aan boodschappen bezorgd", "numberOfItems": len(_met),
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": r_["naam"], "url": f"{BASE}{path}#{_slug(r_['naam'])}"} for i, r_ in enumerate(_met)]}]
        schrijf(path, page(path, title, desc, head, body, ld, actief="/goedkoopste-supermarkt/", og_title="Online boodschappen: wie bezorgt het goedkoopst?",
                           extra_css=".vglt td,.vglt th{min-width:120px;vertical-align:top;font-size:.92em}.vglt td:first-child{min-width:110px}"))
        made.append((path, "0.8"))
        print("Online boodschappen:", ", ".join(f"{r_['naam']} {_bedr(r_)}" for r_ in _met))
    except Exception as _e:
        import traceback; traceback.print_exc()
        print("Online boodschappen-pagina overgeslagen:", _e)
    # Onderlinge vergelijkingen: "AH of Jumbo, wie is goedkoper?"
    for a, b in paren:
        ra, rb = next(r for r in PAK if r["si"] == a), next(r for r in PAK if r["si"] == b)
        win, lose = (ra, rb) if ra["tot"] <= rb["tot"] else (rb, ra)
        diff = lose["tot"] - win["tot"]; pct = round((lose["tot"] / win["tot"] - 1) * 100)
        path = f"/vergelijk-supermarkten/{stores[a]['id']}-of-{stores[b]['id']}/"
        wins_a = sum(1 for t in PICKED if PICKED[t][0][0] == a); wins_b = sum(1 for t in PICKED if PICKED[t][0][0] == b)
        regels = "".join(f'<tr><td>{esc(cap(t))}</td><td class="p">{eur(va)}</td><td class="p">{eur(vb)}</td></tr>' for (t, va, _, _), (_, vb, _, _) in zip(ra["regels"], rb["regels"]))
        title = f"{nm(a)} of {nm(b)}: {nm(win['si'])} is {pct}% goedkoper ({MAAND})"
        desc = f"Dezelfde {len(PAKTERMEN)} boodschappen kosten bij {nm(win['si'])} {eur(win['tot'])} en bij {nm(lose['si'])} {eur(lose['tot'])}. Bekijk per product wie goedkoper is. Prijzen van {DATUM}."
        ch, cld = crumbs(("Goedkoopste supermarkt", "/goedkoopste-supermarkt/"), (f"{nm(a)} of {nm(b)}", None))
        faq = [(f"Is {nm(a)} goedkoper dan {nm(b)}?", f"{'Ja' if win['si'] == a else 'Nee'}. Voor dezelfde {len(PAKTERMEN)} boodschappen betaal je bij {nm(win['si'])} {eur(win['tot'])} en bij {nm(lose['si'])} {eur(lose['tot'])}: {eur(diff)} ({pct}%) verschil.")]
        # Zoekvraag "welke winkel is goedkoper, jumbo of albert heijn": per product tellen wie het goedkoopst is (uit dezelfde data als de notitie onderaan).
        # Alleen boodschappen die bij allebei echt gevonden zijn (geen "niet gevonden"-schatting).
        _bb = [(va, vb) for (_, va, _, ma), (_, vb, _, mb) in zip(ra["regels"], rb["regels"]) if not ma and not mb]
        _pa = sum(1 for va, vb in _bb if va < vb - .005); _pb = sum(1 for va, vb in _bb if vb < va - .005); _pg = len(_bb) - _pa - _pb
        if len(_bb) >= 5:
            faq.append((f"Welke winkel is goedkoper: {nm(a)} of {nm(b)}?", f"In totaal {nm(win['si'])}. Per boodschap wisselt het: van de {len(_bb)} boodschappen die bij allebei te koop zijn, is {nm(a)} bij {_pa} goedkoper en {nm(b)} bij {_pb}"
                        + (f"; bij {_pg} is de prijs gelijk" if _pg else "") + f". Van alle {nlg(len(PICKED))} producten op deze site is {nm(a)} bij {wins_a} de goedkoopste van alle supermarkten en {nm(b)} bij {wins_b}. Prijzen van {DATUM}."))
        _vs = sorted(((t, va, vb) for (t, va, _, _), (_, vb, _, _) in zip(ra["regels"], rb["regels"])), key=lambda x: -abs(x[1] - x[2]))[:3]
        _grootst = "".join(f"<li>{esc(cap(t))}: {eur(abs(va - vb))} goedkoper bij {esc(nm(a) if va < vb else nm(b))}</li>" for t, va, vb in _vs if abs(va - vb) >= .05)
        head = ch + f"<h1>{esc(nm(a))} of {esc(nm(b))}: wie is goedkoper?</h1><p class=\"lead\">{esc(nm(win['si']))} is {pct}% goedkoper: {eur(win['tot'])} tegen {eur(lose['tot'])} voor dezelfde {len(PAKTERMEN)} boodschappen" + (" (een klein verschil)" if pct <= 3 else "") + f". <span class=\"sub\">Prijzen van {DATUM}.</span></p>"
        body = (f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Boodschap</th><th style="text-align:right">{esc(nm(a))}</th><th style="text-align:right">{esc(nm(b))}</th></tr></thead><tbody>{regels}'
                f'<tr class="win"><td><b>Totaal</b></td><td class="p">{tag(ra["tot"])}</td><td class="p">{tag(rb["tot"])}</td></tr></tbody></table></div>'
                + (f'<h2>De grootste verschillen</h2><ul>{_grootst}</ul>' if _grootst else "")
                + f'<p class="note">Van de {len(PICKED)} producten op deze site is {esc(nm(a))} bij {wins_a} het goedkoopst en {esc(nm(b))} bij {wins_b}. Bijgewerkt op {DATUM}. '
                'We vergelijken steeds het goedkoopste vergelijkbare product, inclusief aanbiedingen. Prijzen kunnen per winkel en per dag verschillen; de kassa is leidend. <a href="/zo-vergelijken-wij/">Zo vergelijken wij</a></p>'
                f'{faq_html(faq)}<p><a href="/supermarkt/{stores[a]["id"]}/">Alles over {esc(nm(a))}</a> · <a href="/supermarkt/{stores[b]["id"]}/">Alles over {esc(nm(b))}</a> · <a href="/goedkoopste-supermarkt/">Alle supermarkten</a></p><a class="cta" href="/">Vergelijk je eigen lijst</a>')
        schrijf(path, page(path, title, desc, head, body, [cld, faq_ld(faq)], actief="/goedkoopste-supermarkt/"))
        made.append((path, "0.6"))
    # Oude of omgekeerde adressen (bijv. /plus-of-ah/ of een paar met een winkel die nu niet meer meedoet) doorsturen.
    # Zonder "!" (niet geforceerd): bestaat de pagina, dan wint die gewoon.
    _ids = [s_["id"] for s_ in stores] + [x for x in _PAAR_VOLGORDE if x not in {s_["id"] for s_ in stores}] + ["aldi", "ekoplaza"]
    _ids = list(dict.fromkeys(_ids))
    _bestaand = {(stores[a]["id"], stores[b]["id"]) for a, b in paren}
    _regels = []
    for x in _ids:
        for y in _ids:
            if x == y or (x, y) in _bestaand: continue
            doel = f"/vergelijk-supermarkten/{y}-of-{x}/" if (y, x) in _bestaand else "/goedkoopste-supermarkt/"
            _regels.append(f"/vergelijk-supermarkten/{x}-of-{y}/ {doel} {301 if (y, x) in _bestaand else 302}")
            _regels.append(f"/vergelijk-supermarkten/{x}-of-{y} {doel} {301 if (y, x) in _bestaand else 302}")
    # Supermarktpagina die vandaag niet gebouwd wordt (geen actuele prijzen, bijv. Vomar sinds het ophalen in dec 2026 mislukt):
    # tijdelijk (302) naar het overzicht in plaats van een 404. Bestaat de pagina weer, dan wint die (niet geforceerd).
    for x in _ids:
        if x not in ACTIEF: _regels += [f"/supermarkt/{x}/ /goedkoopste-supermarkt/ 302", f"/supermarkt/{x} /goedkoopste-supermarkt/ 302"]
    with open(os.path.join(OUT, "_redirects"), "a") as _f: _f.write("\n".join(_regels) + "\n")

# ---------- supermarktpagina's ----------
SVW = sorted([si for si, s in enumerate(stores) if s["count"] and any(o["s"] == s["id"] for o in NU_GELDIG)], key=lambda si: nm(si))
_SVW_ISO = datetime.date.fromisoformat(VANDAAG).isocalendar()
SVW_NU = SVW[(_SVW_ISO[0] * 53 + _SVW_ISO[1]) % len(SVW)] if SVW else None
for si, s in enumerate(stores):
    if not s["count"]: continue
    sid = s["id"]; nm_ = NAMEN.get(sid, s["name"]); path = f"/supermarkt/{sid}/"
    wint = [t for t in PICKED if PICKED[t][0][0] == si]
    acties = sorted([o for o in NU_GELDIG if o["s"] == sid], key=lambda o: -o["pct"])
    r = next((r for r in PAK if r["si"] == si), None)
    rang = PAKRANG.get(si)
    kern = (f"{nm_} staat op plek {rang} van de {len(PAK)} supermarkten: dezelfde boodschappen kosten er {eur(r['tot'])}" + (f", {eur(r['tot'] - PAK[0]['tot'])} meer dan bij {nm(PAK[0]['si'])}." if rang > 1 else ", de laagste prijs van allemaal.")) if r else (f"{nm_} verkoopt alleen biologische producten. Daarom staat {nm_} niet in de ranglijst met gewone supermarkten; per product kun je de prijzen wel vergelijken." if sid in BIO_WINKELS else f"Van {nm_} staan te weinig producten online voor een eerlijke vergelijking van het hele mandje.")
    title = f"Is {nm_} goedkoop? Prijzen en aanbiedingen vergeleken ({MAAND})"
    desc = f"{kern} Bekijk welke producten bij {nm_} het goedkoopst zijn" + (f" en alle {nlg(len(acties))} aanbiedingen van deze week." if acties else ".")
    if r:
        # Korte zinnen, zodat de omschrijving binnen 160 tekens blijft en het aanbod (zoekvragen als "hoogvliet assortiment") erin staat.
        _k1 = f"{nm_} staat op plek {rang} van {len(PAK)}: hetzelfde mandje kost er {eur(r['tot'])}" + (f" ({eur(r['tot'] - PAK[0]['tot'])} meer dan {nm(PAK[0]['si'])})." if rang > 1 else ", het laagst van allemaal.")
        _k2 = f" {len(acties):,} aanbiedingen deze week.".replace(",", ".") if acties else ""
        _k3 = f" {s['count']:,} producten vergeleken.".replace(",", ".")
        for _d in (_k1 + _k2 + _k3, _k1 + _k2, _k1 + _k3, _k1):
            if len(_d) <= 160: desc = _d; break
    if not r and sid not in BIO_WINKELS:
        # "Te weinig producten online" als hele omschrijving lokt niemand; noem wat er wel op de pagina staat (in korte zinnen, page() kort in op een hele zin).
        desc = (f"{nm_} vergeleken met andere supermarkten" + (f": {nlg(len(acties))} aanbiedingen deze week" if acties else "")
                + (f", {len(wint)} producten die bij {nm_} het goedkoopst zijn" if wint else "") + f". {s['count']:,} producten van {nm_} in de vergelijking.".replace(",", ".")
                + f" Bijgewerkt op {DATUM}.")
    ch, cld = crumbs(("Goedkoopste supermarkt", "/goedkoopste-supermarkt/"), (nm_, None))
    head = ch + f"<h1>Is {esc(nm_)} goedkoop?</h1><p class=\"lead\">{esc(kern)}</p>"
    body = ""
    if acties:
        body += f'<h2>{"AH Bonus" if sid == "ah" else "Aanbiedingen"} van deze week</h2><ul class="offers">{"".join(offer_card(o) for o in acties[:12])}</ul><a class="cta" href="/aanbiedingen/{sid}/">Alle {nlg(len(acties))} aanbiedingen van {esc(nm_)}</a>'
    if wint:
        body += f"<h2>Hier is {esc(nm_)} het goedkoopst</h2><ul class=\"links\">" + "".join(f'<li><a href="/vergelijk/{slug(t)}/">{esc(cap(t))}</a></li>' for t in wint[:60]) + "</ul>"
    body += f"<h2>{esc(nm_)} vergelijken met</h2><ul class=\"links\">" + "".join(f'<li><a href="/vergelijk-supermarkten/{stores[a]["id"]}-of-{stores[b]["id"]}/">{esc(nm(b if a == si else a))}</a></li>' for a, b in itertools.combinations(PAAR_SI, 2) if si in (a, b)) + "</ul>" if r and si in PAAR_SI else ""
    hier = [m_ for m_ in MAAL if m_["rang"] and m_["rang"][0][0] == si]
    top3 = [m_ for m_ in MAAL if any(x[0] == si for x in m_["rang"][:3]) and m_ not in hier]
    if hier or top3:
        body += (f"<h2>Complete maaltijden: goedkoop bij {esc(nm_)}</h2>" + (f"<p>Hier is {esc(nm_)} de goedkoopste supermarkt voor het hele gerecht:</p><ul class=\"links\">" + "".join(f'<li><a href="/maaltijden/{m_["slug"]}/">{esc(m_["naam"])}</a> ({eur(m_["rang"][0][1]["tot"])})</li>' for m_ in hier) + "</ul>" if hier else "")
                 + (f"<p>Bij deze maaltijden hoort {esc(nm_)} bij de 3 goedkoopste:</p><ul class=\"links\">" + "".join(f'<li><a href="/maaltijden/{m_["slug"]}/">{esc(m_["naam"])}</a></li>' for m_ in top3) + "</ul>" if top3 else ""))
    if si == SVW_NU: body += f'<div class="panel"><b>{esc(nm_)} is deze week de supermarkt van de week.</b> <a href="/supermarkt-van-de-week/">Bekijk de beste aanbiedingen en de acties die toch niet voordelig zijn</a></div>'
    # Veelgestelde vragen (zoekvragen als "assortiment hoogvliet", "hoogvliet producten"): alleen cijfers die hierboven al staan.
    def _nl(n): return f"{n:,}".replace(",", ".")
    sfaq = [(f"Is {nm_} goedkoop?", kern)]
    sfaq.append((f"Hoeveel producten van {nm_} vergelijken jullie?", f"{s['count']:,} producten van {nm_} staan in onze vergelijking (stand {DATUM}).".replace(",", ".")
                 + (f" Bij {len(wint)} soorten producten is {nm_} de goedkoopste supermarkt; die staan op deze pagina." if wint else "")))
    if acties:
        _bt = max([o for o in acties if (o.get("c") or "Overig") not in ("Overig", "Huishouden", "Verzorging en baby", "Huisdieren") and o["pct"] <= .75] or acties, key=lambda o: o["pct"])  # eten en drinken eerst, zoals op /aanbiedingen/<winkel>/
        sfaq.append((f"Hoeveel aanbiedingen heeft {nm_} deze week?", f"In week {datetime.date.fromisoformat(VANDAAG).isocalendar()[1]} heeft {nm_} {_nl(len(acties))} acties."
                     + (f" De grootste korting: {_bt['n']} voor {eur(_bt['p'])}" + (f" in plaats van {eur(_bt['was'])}" if _bt.get("was") else "") + f" ({round(_bt['pct'] * 100)}% korting)." if _bt.get("pct") else "")))
    body += faq_html(sfaq)
    body += f'<p class="note">{s["count"]:,} producten van {esc(nm_)} in de vergelijking. Bijgewerkt op {DATUM}.</p>'.replace(",", ".")
    schrijf(path, page(path, title, desc, head, body, [cld, faq_ld(sfaq)], actief="/goedkoopste-supermarkt/"))
    made.append((path, "0.6"))

# Lidl telt alleen mee met de lopende acties (eigen_prijzen.py). Op zondag zijn die afgelopen en beginnen de nieuwe pas maandag:
# dan stond Lidl niet in de prijsdata, verdween /supermarkt/lidl/ uit de sitemap en stuurde Netlify het adres door (elke zondag).
# Zo'n pagina blijft nu staan, met wat er wel bekend is.
for sid in [w_ for w_ in ("lidl",) if w_ in winkels_o]:  # alleen Lidl; Nettorama heeft bewust geen supermarktpagina (alleen een folder)
    path = f"/supermarkt/{sid}/"
    if any(p_ == path for p_, _ in made): continue
    nm_ = NAMEN[sid]
    straks = sorted([o for o in OFFERS if o["s"] == sid and o.get("v") and o["v"] > VANDAAG], key=lambda o: -o["pct"])
    kern = f"Van {nm_} staan vandaag geen lopende boodschappenprijzen in de vergelijking."
    if straks:
        _dag = min(o["v"] for o in straks); _n1 = sum(1 for o in straks if o["v"] == _dag)
        kern += f" Vanaf {kortdag(_dag)} {'begint' if _n1 == 1 else 'beginnen'} {nlg(_n1)} nieuwe {'aanbieding' if _n1 == 1 else 'aanbiedingen'}; dan vergelijken we die weer met de andere supermarkten."
    else: kern += f" Zodra {nm_} nieuwe prijzen online zet, vergelijken we die weer met de andere supermarkten."
    title = f"Is {nm_} goedkoop? Prijzen en aanbiedingen vergeleken ({MAAND})"
    desc = (f"Vanaf {kortdag(_dag)} {nlg(_n1)} nieuwe {nm_}-aanbieding{'' if _n1 == 1 else 'en'}, hier nu al te bekijken. " if straks else "") + f"Wij vergelijken de aanbiedingen van {nm_} met de prijzen van de andere supermarkten."
    ch, cld = crumbs(("Goedkoopste supermarkt", "/goedkoopste-supermarkt/"), (nm_, None))
    body = ""
    if straks: body += f'<h2>Binnenkort in de aanbieding</h2><ul class="offers">{"".join(offer_card(o) for o in straks[:24])}</ul>'
    body += (f'<ul class="links"><li><a href="/aanbiedingen/{sid}/">{esc(nm_)} aanbiedingen</a></li><li><a href="/aanbiedingen/{sid}/volgende-week/">{esc(nm_)} volgende week</a></li>'
             '<li><a href="/goedkoopste-supermarkt/">Goedkoopste supermarkt</a></li></ul>')
    sfaq = [(f"Is {nm_} goedkoop?", kern)]
    body += faq_html(sfaq) + f'<p class="note">Bijgewerkt op {DATUM}.</p>'
    schrijf(path, page(path, title, desc, ch + f"<h1>Is {esc(nm_)} goedkoop?</h1><p class=\"lead\">{esc(kern)}</p>", body, [cld, faq_ld(sfaq)], actief="/goedkoopste-supermarkt/"))
    made.append((path, "0.6"))
    print("supermarktpagina zonder lopende prijzen:", sid)

# ---------- Supermarkt van de week: elke week een andere supermarkt uitgelicht, op vaste volgorde (geen voorkeur, niemand betaalt) ----------
if SVW:
    _iso = datetime.date.fromisoformat(VANDAAG).isocalendar(); _wk = _iso[1]
    _ma = datetime.date.fromisoformat(VANDAAG) - datetime.timedelta(days=_iso[2] - 1)
    def svw_si(k): return SVW[(_iso[0] * 53 + _wk + k) % len(SVW)]
    si = svw_si(0); s = stores[si]; sid = s["id"]; nm_ = nm(si); path = "/supermarkt-van-de-week/"
    acties = [o for o in NU_GELDIG if o["s"] == sid]
    n_top = sum(1 for o in acties if o.get("ds") == "top"); n_let = sum(1 for o in acties if o.get("ds") == "let")
    beste = sorted(acties, key=lambda o: (o.get("ds") != "top", -o["pct"]))[:12]
    opletten = sorted([o for o in acties if o.get("ds") == "let"], key=lambda o: -o["pct"])[:6]
    r = next((r for r in PAK if r["si"] == si), None); rang = PAKRANG.get(si)
    wint = [t for t in PICKED if PICKED[t][0][0] == si]
    hier = [m_ for m_ in MAAL if m_["rang"] and m_["rang"][0][0] == si]
    title = f"Supermarkt van de week {_wk}: {nm_} onder de loep"
    desc = (f"Deze week lichten we {nm_} uit" + (f": plek {rang} van {len(PAK)} in onze prijsvergelijking" if r else "") + f", {nlg(len(acties))} aanbiedingen"
            + (f", waarvan {n_top} de laagste prijs per kilo van alle supermarkten" if n_top else "") + ". Elke week een andere supermarkt.")
    ch, cld = crumbs(("Goedkoopste supermarkt", "/goedkoopste-supermarkt/"), ("Supermarkt van de week", None))
    head = (ch + f"<h1>Supermarkt van de week: {esc(nm_)}</h1>"
            f"<p class=\"lead\"><b>In week {_wk} ({kortdag(_ma.isoformat())} t/m {kortdag((_ma + datetime.timedelta(days=6)).isoformat())}) is {esc(nm_)} de supermarkt van de week.</b> "
            + (f"{esc(nm_)} staat op plek {rang} van {len(PAK)} in onze prijsvergelijking en heeft " if r else f"{esc(nm_)} heeft ")
            + f"{nlg(len(acties))} aanbiedingen" + (f", waarvan {n_top} de laagste prijs per kilo of liter van alle supermarkten" if n_top else "") + ". "
            "Elke week zetten we een andere supermarkt in de schijnwerpers, op vaste volgorde. Niemand betaalt voor een plek.</p>")
    feiten = []
    if r: feiten.append(f"<li><b>Plek {rang} van {len(PAK)}</b> in onze vergelijking: een vast mandje van {len(PAKTERMEN)} boodschappen kost er {eur(r['tot'])}" + (f", {eur(r['tot'] - PAK[0]['tot'])} meer dan bij {esc(nm(PAK[0]['si']))}." if rang > 1 else ", het laagste van alle supermarkten.") + "</li>")
    feiten.append(f"<li><b>{nlg(len(acties))} aanbiedingen</b> deze week" + (f", waarvan <b>{n_top}</b> de laagste prijs per kilo of liter van alle supermarkten" if n_top else "") + ".</li>")
    if n_let: feiten.append(f"<li>Bij <b>{n_let}</b> acties is een vergelijkbaar product zonder actie al goedkoper. Die staan hieronder.</li>")
    if wint: feiten.append(f"<li>Bij <b>{len(wint)}</b> producten is {esc(nm_)} de goedkoopste supermarkt.</li>")
    if hier: feiten.append(f"<li>Voor <b>{len(hier)}</b> complete maaltijden is {esc(nm_)} de goedkoopste.</li>")
    body = f'<div class="panel"><h2 style="margin-top:0">{esc(nm_)} in het kort</h2><ul>{"".join(feiten)}</ul></div>'
    if beste: body += f'<h2>De beste aanbiedingen van {esc(nm_)}</h2><ul class="offers">{"".join(offer_card(o) for o in beste)}</ul><a class="cta" href="/aanbiedingen/{sid}/">Alle {nlg(len(acties))} aanbiedingen van {esc(nm_)}</a>'
    if opletten: body += f'<h2>Let op: deze acties zijn niet het voordeligst</h2><p>Een actie is niet altijd goedkoop. Bij deze producten betaal je per kilo of liter minder voor een vergelijkbaar product zonder actie.</p><ul class="offers">{"".join(offer_card(o) for o in opletten)}</ul>'
    if wint: body += f"<h2>Hier is {esc(nm_)} het goedkoopst</h2><ul class=\"links\">" + "".join(f'<li><a href="/vergelijk/{slug(t)}/">{esc(cap(t))}</a></li>' for t in wint[:30]) + "</ul>"
    if hier: body += f"<h2>Complete maaltijden: het goedkoopst bij {esc(nm_)}</h2><ul class=\"links\">" + "".join(f'<li><a href="/maaltijden/{m_["slug"]}/">{esc(m_["naam"])}</a> ({eur(m_["rang"][0][1]["tot"])})</li>' for m_ in hier[:10]) + "</ul>"
    volgorde = "".join(f'<li>Week {(_ma + datetime.timedelta(weeks=k)).isocalendar()[1]}: <a href="/supermarkt/{stores[svw_si(k)]["id"]}/">{esc(nm(svw_si(k)))}</a>{" (nu)" if k == 0 else ""}</li>' for k in range(0, 4))
    body += (f'<h2>De komende weken</h2><p>Alle {len(SVW)} supermarkten komen om de beurt aan bod.</p><ul>{volgorde}</ul>'
             f'<p><a href="/supermarkt/{sid}/">Is {esc(nm_)} goedkoop?</a> · <a href="/goedkoopste-supermarkt/">Goedkoopste supermarkt</a> · <a href="/aanbiedingen/">Alle aanbiedingen</a></p>'
             f'<p class="note">Bijgewerkt op {DATUM}. De keuze volgt een vaste volgorde op alfabet; dat een supermarkt hier staat, zegt niets over of hij goedkoop is.</p>')
    faq = [("Wat is de supermarkt van de week?", f"Elke week bekijken we één supermarkt van dichtbij: de prijs van een vast boodschappenmandje, de beste aanbiedingen en de acties die toch niet voordelig zijn. Deze week is dat {nm_}."),
           ("Hoe wordt de supermarkt van de week gekozen?", f"Op een vaste volgorde: alle {len(SVW)} supermarkten komen om de beurt aan bod. Een supermarkt kan deze plek niet kopen.")]
    body += faq_html(faq)
    ld = [cld, faq_ld(faq), {"@context": "https://schema.org", "@type": "Article", "headline": f"Supermarkt van de week {_wk}: {nm_}", "description": desc, "url": BASE + path,
          "datePublished": _ma.isoformat(), "dateModified": VANDAAG, "inLanguage": "nl-NL",
          "author": {"@type": "Person", "name": "Erik Beltman"}, "publisher": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/"},
          "about": {"@type": "GroceryStore", "name": nm_}, "mainEntityOfPage": BASE + path}]
    schrijf(path, page(path, title, desc, head, body, ld, actief="/goedkoopste-supermarkt/"))
    made.append((path, "0.8"))
    print("Supermarkt van de week:", nm_)

# ---------- Goedkoopste supermarkt per stad: welke ketens zitten er (OpenStreetMap) en wat kost het vaste mandje daar ----------
STEDEN_PAD = os.path.join(ROOT, "data", "supermarkten-steden.json")
STEDEN = [(x["naam"], x["osm"], x["regio"]) for x in json.load(open(os.path.join(ROOT, "scripts", "steden.json")))]  # (naam op de site, naam in OpenStreetMap, regio)
STADPAGINAS = []
if PAK and os.path.exists(STEDEN_PAD):
    _sd = json.load(open(STEDEN_PAD)); _osm = _sd.get("steden", {})
    # Eigen aanvullingen/correcties (bijv. een winkel die in OpenStreetMap nog ontbreekt): {"Rijssen": {"lidl": 1}}; 0 = weghalen.
    try:
        for _st, _k in json.load(open(os.path.join(ROOT, "data", "steden-aanvullingen.json"))).items():
            _osm.setdefault(_st, {}).update(_k); _osm[_st] = {k: v for k, v in _osm[_st].items() if v}
    except FileNotFoundError: pass
    _si_van = {stores[r["si"]]["id"]: r["si"] for r in PAK}
    _maand = MAAND
    # De vaste lijst (Twente en grote steden) plus elke andere plaats met minstens 3 ketens die we vergelijken.
    _vast = {o for _, o, _ in STEDEN}
    _alle = STEDEN + [(o, o, "") for o in sorted(_osm) if o not in _vast and len(_osm[o]) >= 3]
    _slugs = set()
    for naam, osmnaam, regio in _alle:
        tel = _osm.get(osmnaam) or {}
        rijen = sorted((r for r in PAK if stores[r["si"]]["id"] in tel), key=lambda r: r["tot"])
        if len(rijen) < 2 or slug(naam) in _slugs: continue
        _slugs.add(slug(naam))
        STADPAGINAS.append((naam, slug(naam), regio, rijen, tel, osmnaam))
    # Plaatsen in de buurt (op afstand tussen de middens van de winkels in OpenStreetMap).
    _mid = _sd.get("midden", {})
    # Search Console (dec 2026): de ruim 340 losse plaatspagina's kregen samen nul vertoningen (te veel bijna gelijke pagina's).
    # Nu: een eigen pagina alleen voor de vaste lijst (Twente en grote steden); alle andere plaatsen staan op een sterke pagina
    # per provincie, en hun oude adres stuurt daarheen door (301).
    _PROV = json.load(open(os.path.join(ROOT, "scripts", "provincies.json"), encoding="utf-8"))
    def _prov(osmnaam):
        if osmnaam in _PROV: return _PROV[osmnaam]
        if osmnaam not in _mid: return ""
        la, lo = _mid[osmnaam]  # onbekende plaats: provincie van de dichtstbijzijnde bekende plaats
        kand = sorted((((_mid[x][0] - la) * 111) ** 2 + ((_mid[x][1] - lo) * 68) ** 2, x) for x in _PROV if x in _mid)
        return _PROV[kand[0][1]] if kand else ""
    PROVSLUG = lambda pv: "provincie-" + slug(pv)
    STAD_PROV = {x[1]: _prov(x[5]) for x in STADPAGINAS}
    EIGEN = {x[1] for x in STADPAGINAS if x[5] in _vast}
    STAD_DOOR = {x[1]: PROVSLUG(STAD_PROV[x[1]]) for x in STADPAGINAS if x[1] not in EIGEN and STAD_PROV[x[1]]}
    _stadlink = lambda sl_, n_: (f'/goedkoopste-supermarkt-in/{sl_}/' if sl_ in EIGEN else f'/goedkoopste-supermarkt-in/{STAD_DOOR.get(sl_, "")}/#{sl_}'.replace("//#", "/#"))
    def _buren(osmnaam, n=6):
        if osmnaam not in _mid: return []
        la, lo = _mid[osmnaam]
        kand = [(((_mid[x[5]][0] - la) * 111) ** 2 + ((_mid[x[5]][1] - lo) * 68) ** 2, x) for x in STADPAGINAS if x[5] != osmnaam and x[5] in _mid and x[1] in EIGEN]
        return [x for d2, x in sorted(kand, key=lambda t: t[0])[:n] if d2 < 40 ** 2]
    for naam, sl, regio, rijen, tel, osmnaam in STADPAGINAS:
        if sl not in EIGEN: continue
        path = f"/goedkoopste-supermarkt-in/{sl}/"
        w, l = rijen[0], rijen[-1]; vers = l["tot"] - w["tot"]; n_fil = sum(tel.values())
        title = f"Goedkoopste supermarkt in {naam} ({_maand}): {nm(w['si'])}"
        if len(title) > 60: title = f"Goedkoopste supermarkt in {naam}: {nm(w['si'])}"  # Google kort titels boven ± 60 tekens af; maand valt dan weg
        desc = (f"Welke supermarkt in {naam} is het goedkoopst? We vergeleken {len(PAKTERMEN)} vaste boodschappen bij de {len(rijen)} ketens in {naam}. "
                f"{nm(w['si'])} is het goedkoopst met {eur(w['tot'])}.")
        trs = "".join(f'<tr{" class=win" if i == 0 else ""}><td><b>{i + 1}. <a href="/supermarkt/{stores[r["si"]]["id"]}/">{esc(nm(r["si"]))}</a></b>'
                      f'<span class=sub>{tel[stores[r["si"]]["id"]]} {"vestiging" if tel[stores[r["si"]]["id"]] == 1 else "vestigingen"} in {esc(naam)}</span></td>'
                      f'<td class="p">{tag(r["tot"])}</td><td class="p">{"" if i == 0 else "+ " + eur(r["tot"] - w["tot"])}</td></tr>' for i, r in enumerate(rijen))
        ch, cld = crumbs(("Goedkoopste supermarkt", "/goedkoopste-supermarkt/"), ("Per stad", "/goedkoopste-supermarkt-in/"), (naam, None))
        head = ch + f'<h1>Goedkoopste supermarkt in {esc(naam)}</h1><p class="lead">In {esc(naam)} zitten {n_fil} supermarkten van {len(rijen)} ketens die wij vergelijken. Voor een vast mandje van {len(PAKTERMEN)} boodschappen ben je bij <b>{esc(nm(w["si"]))}</b> het goedkoopst uit: {eur(w["tot"])}.</p>'
        kort = (f'<div class="panel kort"><h2 style="margin-top:0">In het kort</h2><ul>'
                f'<li><b>Goedkoopste supermarkt in {esc(naam)}:</b> {esc(nm(w["si"]))} ({eur(w["tot"])} voor {len(PAKTERMEN)} vaste boodschappen)</li>'
                f'<li><b>Duurste:</b> {esc(nm(l["si"]))} ({eur(l["tot"])}), {eur(vers)} duurder ({round((l["tot"] / w["tot"] - 1) * 100)}%)</li>'
                f'<li><b>Besparing per jaar:</b> ongeveer {eur(vers * 52)} bij één keer per week boodschappen</li>'
                f'<li><b>Supermarkten in {esc(naam)}:</b> {n_fil} winkels van {len(rijen)} ketens</li>'
                f'<li><b>Bijgewerkt:</b> {DATUM}</li></ul></div>')
        body = kort + (f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Supermarkt in {esc(naam)}</th><th class="p">Mandje</th><th class="p">Verschil</th></tr></thead><tbody>{trs}</tbody></table></div>'
                f'<h2>Wat scheelt het?</h2><p>Doe je dezelfde boodschappen bij {esc(nm(w["si"]))} in plaats van bij {esc(nm(l["si"]))}, dan betaal je {eur(vers)} minder. '
                f'Doe je dat elke week, dan scheelt dat ongeveer <b>{eur(vers * 52)} per jaar</b>.</p>'
                f'<p>Het goedkoopst is niet altijd voor elk product dezelfde winkel. <a href="/">Zet je eigen boodschappenlijst erin</a> en kies alleen de supermarkten in {esc(naam)}: dan zie je precies waar jouw boodschappen het minst kosten.</p>'
                f'<h2>Aanbiedingen deze week in {esc(naam)}</h2><ul class="links">' + "".join(f'<li><a href="/aanbiedingen/{stores[r["si"]]["id"]}/">{"AH Bonus" if stores[r["si"]]["id"] == "ah" else esc(nm(r["si"])) + " aanbiedingen"}</a></li>' for r in rijen if stores[r["si"]]["id"] in winkels_o) + '</ul>'
                + ((lambda bb: f'<h2>Supermarkten in de buurt van {esc(naam)}</h2><ul class="links">' + "".join(f'<li><a href="/goedkoopste-supermarkt-in/{x[1]}/">Goedkoopste supermarkt in {esc(x[0])}</a></li>' for x in bb) + '</ul>' if bb else "")(_buren(osmnaam)))
                + f'<p class="note">Prijzen van {DATUM}, gelijk aan de prijzen in de webwinkel van elke keten; in een enkele winkel kan de prijs afwijken. Welke supermarkten er in {esc(naam)} zitten, komt uit OpenStreetMap (© <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap-bijdragers</a>). Mist er een winkel? <a href="/tips/">Laat het weten</a>. <a href="/goedkoopste-supermarkt/">Ranglijst van heel Nederland</a> · <a href="/goedkoopste-supermarkt-in/">Alle steden</a></p>')
        if STAD_PROV.get(sl):
            body = body.replace('<p class="note">Prijzen van', f'<p><a class="cta" href="/goedkoopste-supermarkt-in/{PROVSLUG(STAD_PROV[sl])}/">Goedkoopste supermarkt in de provincie {esc(STAD_PROV[sl])}</a></p><p class="note">Prijzen van', 1)
        faq = [(f"Wat is de goedkoopste supermarkt in {naam}?", f"In {_maand} is {nm(w['si'])} de goedkoopste supermarkt in {naam}: {len(PAKTERMEN)} vaste boodschappen kosten daar {eur(w['tot'])}." + (f" Daarna volgt {nm(rijen[1]['si'])} ({eur(rijen[1]['tot'])})." if len(rijen) > 1 else "")),
               (f"Welke supermarkten zitten er in {naam}?", f"Van de ketens die wij vergelijken zitten in {naam}: " + ", ".join(f"{nm(r['si'])} ({tel[stores[r['si']]['id']]})" for r in rijen) + "."),
               (f"Hoeveel bespaar je in {naam} bij de goedkoopste supermarkt?", f"Wie dezelfde {len(PAKTERMEN)} boodschappen bij {nm(w['si'])} haalt in plaats van bij {nm(l['si'])}, betaalt {eur(vers)} minder. Bij één keer per week boodschappen is dat ongeveer {eur(vers * 52)} per jaar."),
               (f"Hoe is de goedkoopste supermarkt in {naam} bepaald?", f"We rekenen elke dag een vast mandje van {len(PAKTERMEN)} gewone boodschappen (zoals melk, brood, eieren en kaas) door met de actuele prijzen uit de webwinkels van de supermarkten, inclusief aanbiedingen. Daarna tonen we alleen de ketens die in {naam} een winkel hebben.")]
        body += faq_html(faq)
        ld_pagina = {"@context": "https://schema.org", "@type": "WebPage", "name": f"Goedkoopste supermarkt in {naam}", "url": BASE + path, "inLanguage": "nl-NL",
                     "dateModified": VANDAAG, "about": {"@type": "City", "name": naam, "containedInPlace": {"@type": "Country", "name": "Nederland"}},
                     "author": {"@type": "Person", "name": "Erik Beltman"}, "publisher": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/"},
                     "mainEntity": {"@type": "ItemList", "name": f"Supermarkten in {naam} van goedkoop naar duur", "itemListOrder": "https://schema.org/ItemListOrderAscending",
                                    "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": nm(r["si"]), "url": f'{BASE}/supermarkt/{stores[r["si"]]["id"]}/'} for i, r in enumerate(rijen)]}}
        schrijf(path, page(path, title, desc, head, body, [cld, ld_pagina, faq_ld(faq)], actief="/goedkoopste-supermarkt/",
                           og_title=f"Goedkoopste supermarkt in {naam}: {nm(w['si'])}", extra_css=".kort ul{margin:0;padding-left:20px}.kort li{margin:4px 0}"))
        made.append((path, "0.6"))
    if STADPAGINAS:
        _PVOLG = ["Groningen", "Friesland", "Drenthe", "Overijssel", "Flevoland", "Gelderland", "Utrecht", "Noord-Holland", "Zuid-Holland", "Zeeland", "Noord-Brabant", "Limburg"]
        PROVPAGINAS = []
        for pv in _PVOLG:
            plaatsen = sorted([x for x in STADPAGINAS if STAD_PROV.get(x[1]) == pv], key=lambda x: x[0].lower().lstrip("'"))
            if not plaatsen: continue
            # Ketens in de provincie: aantal winkels opgeteld over de plaatsen die we kennen
            ptel = {}
            for x in plaatsen:
                for k_, n_ in x[4].items(): ptel[k_] = ptel.get(k_, 0) + n_
            prijen = sorted((r for r in PAK if stores[r["si"]]["id"] in ptel), key=lambda r: r["tot"])
            if len(prijen) < 2: continue
            psl = PROVSLUG(pv); path = f"/goedkoopste-supermarkt-in/{psl}/"
            w, l = prijen[0], prijen[-1]; vers = l["tot"] - w["tot"]
            winst = collections.Counter(nm(x[3][0]["si"]) for x in plaatsen)
            top_naam, top_n = winst.most_common(1)[0]
            title = f"Goedkoopste supermarkt in {pv} ({_maand}): per plaats"
            if len(title) > 60: title = f"Goedkoopste supermarkt in {pv}: per plaats"
            desc = (f"Welke supermarkt is het goedkoopst in {pv}? Ranglijst voor {len(plaatsen)} plaatsen in {pv}, op een vast mandje van {len(PAKTERMEN)} boodschappen. "
                    f"In {top_n} van de {len(plaatsen)} plaatsen is {top_naam} het goedkoopst.")
            trs = "".join(f'<tr{" class=win" if i == 0 else ""}><td><b>{i + 1}. <a href="/supermarkt/{stores[r["si"]]["id"]}/">{esc(nm(r["si"]))}</a></b>'
                          f'<span class=sub>{ptel[stores[r["si"]]["id"]]} {"vestiging" if ptel[stores[r["si"]]["id"]] == 1 else "vestigingen"} in {esc(pv)}</span></td>'
                          f'<td class="p">{tag(r["tot"])}</td><td class="p">{"" if i == 0 else "+ " + eur(r["tot"] - w["tot"])}</td></tr>' for i, r in enumerate(prijen))
            prs = "".join(f'<tr id="{x[1]}"><td><b>' + (f'<a href="/goedkoopste-supermarkt-in/{x[1]}/">{esc(x[0])}</a>' if x[1] in EIGEN else esc(x[0])) + f'</b>'
                          f'<span class=sub>{sum(x[4].values())} winkels, {len(x[3])} ketens: ' + ", ".join(esc(nm(r["si"])) for r in x[3]) + '</span></td>'
                          f'<td class="p"><b>{esc(nm(x[3][0]["si"]))}</b><span class=sub>{eur(x[3][0]["tot"])}</span></td>'
                          f'<td class="p">{eur(x[3][-1]["tot"] - x[3][0]["tot"])}<span class=sub>{esc(nm(x[3][-1]["si"]))} {eur(x[3][-1]["tot"])}</span></td></tr>' for x in plaatsen)
            ch, cld = crumbs(("Goedkoopste supermarkt", "/goedkoopste-supermarkt/"), ("Per stad", "/goedkoopste-supermarkt-in/"), (pv, None))
            head = (ch + f'<h1>Goedkoopste supermarkt in {esc(pv)}</h1><p class="lead">We vergeleken een vast mandje van {len(PAKTERMEN)} boodschappen in {len(plaatsen)} plaatsen in {esc(pv)}. '
                    f'In <b>{top_n} van de {len(plaatsen)}</b> plaatsen is <b>{esc(top_naam)}</b> het goedkoopst. Zoek hieronder je eigen plaats.</p>')
            kort = (f'<div class="panel kort"><h2 style="margin-top:0">In het kort</h2><ul>'
                    f'<li><b>Goedkoopste keten in {esc(pv)}:</b> {esc(nm(w["si"]))} ({eur(w["tot"])} voor {len(PAKTERMEN)} vaste boodschappen)</li>'
                    f'<li><b>Duurste:</b> {esc(nm(l["si"]))} ({eur(l["tot"])}), {eur(vers)} duurder</li>'
                    f'<li><b>Besparing per jaar:</b> ongeveer {eur(vers * 52)} bij één keer per week boodschappen</li>'
                    f'<li><b>Meest gekozen als goedkoopste per plaats:</b> {esc(top_naam)} ({top_n}×)</li>'
                    f'<li><b>Bijgewerkt:</b> {DATUM}</li></ul></div>')
            body = (kort + f'<h2>Ketens in {esc(pv)} van goedkoop naar duur</h2><div class="tblwrap"><table class="ptable"><thead><tr><th>Supermarkt</th><th class="p">Mandje</th><th class="p">Verschil</th></tr></thead><tbody>{trs}</tbody></table></div>'
                    f'<h2>Goedkoopste supermarkt per plaats in {esc(pv)}</h2><p>Per plaats tellen alleen de ketens die daar een winkel hebben. Rechts zie je wat je meer betaalt bij de duurste keten in die plaats.</p>'
                    f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Plaats</th><th class="p">Goedkoopst</th><th class="p">Scheelt</th></tr></thead><tbody>{prs}</tbody></table></div>'
                    f'<p>Het goedkoopst is niet voor elk product dezelfde winkel. <a href="/">Zet je eigen boodschappenlijst erin</a> en kies de supermarkten bij jou in de buurt.</p>'
                    '<h2>Andere provincies</h2><ul class="links">' + "".join(f'<li><a href="/goedkoopste-supermarkt-in/{PROVSLUG(q)}/">Goedkoopste supermarkt in {esc(q)}</a></li>' for q in _PVOLG if q != pv) + '</ul>'
                    f'<p class="note">Prijzen van {DATUM}, gelijk aan de prijzen in de webwinkel van elke keten. Winkels per plaats uit OpenStreetMap (© <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap-bijdragers</a>). Mist er een plaats of winkel? <a href="/tips/">Laat het weten</a>.</p>')
            faq = [(f"Wat is de goedkoopste supermarkt in {pv}?", f"Van de ketens met winkels in {pv} is {nm(w['si'])} het goedkoopst: {len(PAKTERMEN)} vaste boodschappen kosten daar {eur(w['tot'])} ({_maand}). Per plaats kan dat anders zijn, omdat niet elke keten overal zit."),
                   (f"In hoeveel plaatsen in {pv} is {top_naam} het goedkoopst?", f"In {top_n} van de {len(plaatsen)} plaatsen in {pv} die we vergelijken."),
                   (f"Hoeveel bespaar je in {pv} bij de goedkoopste supermarkt?", f"Wie dezelfde boodschappen bij {nm(w['si'])} haalt in plaats van bij {nm(l['si'])}, betaalt {eur(vers)} minder per keer, ongeveer {eur(vers * 52)} per jaar.")]
            body += faq_html(faq)
            ld_p = {"@context": "https://schema.org", "@type": "WebPage", "name": f"Goedkoopste supermarkt in {pv}", "url": BASE + path, "inLanguage": "nl-NL", "dateModified": VANDAAG,
                    "about": {"@type": "AdministrativeArea", "name": pv, "containedInPlace": {"@type": "Country", "name": "Nederland"}},
                    "publisher": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/"}}
            schrijf(path, page(path, title, desc, head, body, [cld, ld_p, faq_ld(faq)], actief="/goedkoopste-supermarkt/",
                               og_title=f"Goedkoopste supermarkt in {pv}", extra_css=".kort ul{margin:0;padding-left:20px}.kort li{margin:4px 0}tr:target{outline:2px solid #f5c518}"))
            made.append((path, "0.7")); PROVPAGINAS.append((pv, psl, len(plaatsen), top_naam))
        # Oude plaatsadressen zonder eigen pagina: blijvend (301) naar hun provinciepagina
        with open(os.path.join(OUT, "_redirects"), "a") as _f:
            _f.write("".join(f"/goedkoopste-supermarkt-in/{sl_}/ /goedkoopste-supermarkt-in/{d_}/ 301\n/goedkoopste-supermarkt-in/{sl_} /goedkoopste-supermarkt-in/{d_}/ 301\n" for sl_, d_ in sorted(STAD_DOOR.items())))
        def _blok(titel, lijst): return f"<h2>{titel}</h2><ul class=\"links\">" + "".join(f'<li><a href="/goedkoopste-supermarkt-in/{s2}/">{esc(n2)}</a> <span class="muted">· {esc(nm(r_[0]["si"]))}</span></li>' for n2, s2, _, r_, _, _ in lijst) + "</ul>"
        tw = [x for x in STADPAGINAS if x[1] in EIGEN and x[2] in ("Twente", "Overijssel")]; gr = sorted([x for x in STADPAGINAS if x[1] in EIGEN and x not in tw], key=lambda x: x[0])
        ch, cld = crumbs(("Goedkoopste supermarkt", "/goedkoopste-supermarkt/"), ("Per stad", None))
        head = ch + f'<h1>Goedkoopste supermarkt per stad en provincie</h1><p class="lead">Niet elke supermarkt zit in elke plaats. Kies je provincie of stad en zie welke supermarkt daar het goedkoopst is, op een vast mandje van {len(PAKTERMEN)} boodschappen.</p>'
        body = ('<h2>Per provincie</h2><ul class="links">' + "".join(f'<li><a href="/goedkoopste-supermarkt-in/{psl}/">{esc(pv)}</a> <span class="muted">· {n_} plaatsen · meestal {esc(tn)}</span></li>' for pv, psl, n_, tn in PROVPAGINAS) + '</ul>'
                + _blok("Twente en Overijssel", tw) + _blok("Grote steden", gr) + f'<p class="note">Winkels per plaats uit OpenStreetMap (© <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap-bijdragers</a>). Prijzen van {DATUM}.</p>')
        schrijf("/goedkoopste-supermarkt-in/", page("/goedkoopste-supermarkt-in/", f"Goedkoopste supermarkt per stad en provincie ({_maand})", f"Welke supermarkt is het goedkoopst bij jou in de buurt? Ranglijsten voor alle 12 provincies en {len(STADPAGINAS)} plaatsen, van Rijssen en Enschede tot Amsterdam en Rotterdam.", head, body, [cld], actief="/goedkoopste-supermarkt/"))
        made.append(("/goedkoopste-supermarkt-in/", "0.7"))
        print("provinciepagina's:", len(PROVPAGINAS), "| eigen stadspagina's:", len(EIGEN), "| doorgestuurd:", len(STAD_DOOR))
    print("stadspagina's:", len(STADPAGINAS))

# ---------- over en privacy ----------
over = f'''<div class="panel"><h2 style="margin-top:0">Eerlijk vergelijken</h2><p>Boodschappenvergelijk is een hobbyproject van Erik. Aan links met ‘Advertentie’ verdien ik iets als je bestelt, en ook onze andere site Bespaarvriend verdient aan sommige links. Een hogere plek in de vergelijking is niet te koop. De volgorde is altijd gewoon: goedkoopste eerst. <a href="/zo-vergelijken-wij/">Lees precies hoe we vergelijken</a>.</p></div>
<h2>Waarom deze site?</h2><p>Boodschappen zijn duur en iedere supermarkt is ergens anders goedkoop. Met deze site zie je in een paar seconden waar jouw lijst het minst kost, zonder dat je zelf tien folders hoeft door te bladeren.</p>
<h2>Waar komen de prijzen vandaan?</h2><p>Elke dag halen we automatisch de prijzen en aanbiedingen op van de webshops van {AANTAL} supermarkten: van {", ".join(NAMEN[s] for s in ACTIEF if s in NAMEN)} de prijzen en aanbiedingen, en van Nettorama de folderaanbiedingen. De gewone prijzen komen deels uit de open dataset van <a href="https://www.checkjebon.nl/" rel="noopener">Checkjebon</a> (MIT-licentie). Vomar en SPAR zetten niet al hun acties als losse prijzen online; daarvan tonen we de gewone prijzen en de acties die wel online staan. Coop is inmiddels PLUS geworden.</p>
<p>Supermarkten kunnen in de winkel een andere prijs hanteren dan online. De prijs aan de kassa is altijd leidend.</p>
<h2>Hoe vergelijken we?</h2><p>Per product zoeken we bij elke supermarkt het voordeligste vergelijkbare product en vergelijken we de prijs per kilo, liter of stuk. Varianten als lactosevrij of biologisch tellen alleen mee als je ernaar zoekt. Lopende aanbiedingen rekenen we mee.</p>
<h2>Wie maakt dit?</h2><p>Erik Beltman uit Rijssen bouwt en onderhoudt de site in zijn vrije tijd. De site kwam onder meer in het nieuws bij <a href="/in-de-media/">Hart van Nederland en RTV Oost</a>. Journalisten vinden cijfers en contact op de <a href="/pers/">perspagina</a>.</p>
<h2>Contact</h2><p>Een fout gezien of een idee? Mail naar <a href="mailto:info@boodschappenvergelijk.nl">info@boodschappenvergelijk.nl</a>.</p>'''
schrijf("/over/", page("/over/", "Over Boodschappenvergelijk: gratis en eerlijk vergelijken", "Boodschappenvergelijk is een gratis hobbyproject. Lees waar de prijzen vandaan komen en hoe we vergelijken.",
    crumbs(("Over deze site", None))[0] + "<h1>Over deze site</h1><p class=\"lead\">Gratis, met de goedkoopste altijd bovenaan. Gemaakt om je geld te besparen.</p>", over,
    [crumbs(("Over deze site", None))[1], {"@context": "https://schema.org", "@type": "AboutPage", "name": "Over Boodschappenvergelijk", "url": BASE + "/over/", "inLanguage": "nl-NL",
      "mainEntity": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/", "logo": BASE + "/icons/icon-512.png", "email": "info@boodschappenvergelijk.nl",
        "founder": {"@type": "Person", "name": "Erik Beltman", "homeLocation": {"@type": "Place", "name": "Rijssen"}}, "description": "Gratis vergelijker van supermarktprijzen, zonder betaalde plekken in de vergelijking."}}]))
# ---------- Zo vergelijken wij: open over de werkwijze, zodat iedereen ziet dat er geen winkel voorgaat ----------
_nprod = sum(1 for p in prods if stores[p[0]].get("count"))
zvw = (f'''<div class="panel"><h2 style="margin-top:0">Onze belofte</h2><ul class="beloftes">
<li><b>Goedkoopste eerst, altijd.</b> De volgorde komt alleen uit de prijs per kilo, liter of stuk. Er is geen knop waarmee ik een winkel hoger kan zetten.</li>
<li><b>Geen betaalde plekken in de vergelijking.</b> Supermarkten en merken kunnen geen hogere plek kopen in de zoekresultaten, je lijst of de ranglijsten.</li>
<li><b>Advertenties herken je.</b> Staat er ‘Advertentie’ bij een link, dan krijg ik een vergoeding als je bestelt. Dat telt niet mee in de vergelijking. Ook onze andere site Bespaarvriend verdient aan sommige links.</li>
<li><b>Voor elke winkel dezelfde regels.</b> Albert Heijn, Lidl of Vomar: alles gaat door dezelfde berekening.</li>
<li><b>Gratis.</b> Dit is een hobbyproject van Erik, zonder abonnement.</li></ul></div>
<h2>Waar komen de prijzen vandaan?</h2><p>Elke dag halen we automatisch de prijzen en aanbiedingen op van de webshops van {AANTAL} supermarkten: van {", ".join(NAMEN[s] for s in ACTIEF if s in NAMEN)} de prijzen en aanbiedingen, en van Nettorama de folderaanbiedingen. Een deel van de gewone prijzen komt uit de open dataset van <a href="https://www.checkjebon.nl/" rel="noopener">Checkjebon</a>. Nu zitten er <b>{_nprod:,}</b> producten in de vergelijking; de laatste update was op {DATUM}.</p>
<p>Online prijzen kunnen afwijken van de winkel. De prijs aan de kassa is altijd leidend.</p>
<h2>Hoe kiezen we het vergelijkbare product?</h2><ul>
<li>Per product zoeken we bij elke supermarkt het <b>voordeligste vergelijkbare</b> product: dezelfde soort, met huismerken en A-merken door elkaar.</li>
<li>We vergelijken de <b>prijs per kilo, liter of stuk</b>, zodat een grote en een kleine verpakking eerlijk naast elkaar staan. Verkopen de meeste winkels iets per stuk (komkommer, avocado), dan vergelijken we per stuk; een product met een andere eenheid of een prijs die niet kan kloppen, zetten we onderaan zonder prijs per kilo.</li>
<li>Varianten zoals lactosevrij, biologisch of light tellen alleen mee als je daar zelf naar zoekt.</li>
<li>Producten waarvan we de inhoud niet kunnen lezen, zetten we onderaan in plaats van ze te raden.</li></ul>
<h2>Aanbiedingen</h2><p>Lopende aanbiedingen rekenen we mee in de prijs, maar alleen in de dagen dat ze echt geldig zijn. We bewaren elke dag de prijzen. Daarmee zie je bij een product of de prijs nu <b>lager of hoger dan normaal</b> is. Normaal is het midden van de laatste 30 metingen bij die winkel. Zo zie je meteen of een "aanbieding" echt voordelig is.</p>
<p>Persoonlijke aanbiedingen (zoals een persoonlijke bonus op je klantenkaart) en zegeltjes kunnen we niet zien. Die tellen dus niet mee.</p>
<h2>Welke supermarkt is het goedkoopst?</h2><p>Daarvoor gebruiken we een vast boodschappenmandje van {len(PAKTERMEN)} gewone producten, van melk en brood tot wasmiddel. Per winkel tellen we het voordeligste vergelijkbare product op, voor dezelfde hoeveelheid. We nemen alleen producten mee die bij álle vergeleken winkels te koop zijn. Zo wordt geen winkel goedkoper omdat hij iets niet verkoopt. Een winkel waar online te veel ontbreekt, laten we in deze ranglijst weg.</p>
<h2>Waarom zie ik verschillende aantallen?</h2><p>Op de site kom je een paar verschillende getallen tegen. Dat is geen fout; ze meten elk iets anders:</p><ul>
<li><b>Vast boodschappenmandje ({len(PAKTERMEN)} boodschappen):</b> voor <a href="/goedkoopste-supermarkt/">de goedkoopste supermarkt</a>. Het volledige mandje heeft {len(PAKKET)} basisproducten, maar we tellen alleen de producten die vandaag bij álle {len(PAK)} vergeleken supermarkten te koop zijn. Daarom kan het aantal per dag iets verschillen. Op de <a href="/goedkoopste-supermarkt-in/">stadspagina's</a> gebruiken we hetzelfde mandje, met alleen de ketens die in die stad zitten.</li>
<li><b>Prijsindex (de basisproducten van het mandje):</b> op <a href="/prijsindex/">de prijsindex</a> volgen we per product de middelste prijs van alle supermarkten. Een product telt mee zodra we het bij minstens 3 supermarkten meten; het hoeft niet bij elke winkel te liggen.</li>
<li><b>Aantal supermarkten bij een product:</b> bij elk product staat bij hoeveel supermarkten we iets vergelijkbaars vonden. Niet elke winkel verkoopt alles.</li>
<li><b>Producten in de vergelijking ({_nprod:,}):</b> alle producten die we vandaag hebben. Veel daarvan zijn bijzondere producten of merken die maar bij één winkel liggen; die zie je wel als je zoekt, maar ze tellen niet mee in het mandje.</li></ul>
<h2>Hoe vaak in de aanbieding?</h2><p>Bij een actie staat hoe vaak hetzelfde product bij dezelfde supermarkt de weken ervoor in de aanbieding was, en over hoeveel weken we dat weten. Eén actie telt één keer, ook als hij over twee kalenderweken loopt. "Vaak in de aanbieding" betekent: in minstens de helft van die weken. Dan hoef je niet te hamsteren. We houden dit bij sinds oktober 2026.</p><h2>Complete maaltijden</h2><p>Bij maaltijden rekenen we met <b>hele verpakkingen</b>, zoals aan de kassa: heb je 300 gram nodig en zit het per 500 gram, dan betaal je 500 gram. Olie, zout en kruiden uit de voorraadkast tellen niet mee. Is een optioneel ingrediënt niet bij elke supermarkt te koop, dan telt het bij geen enkele winkel mee, zodat je overal hetzelfde krijgt voor de prijs. De recepten komen van bekende receptensites; bij elk gerecht staat de bron.</p>
<h2>Fout gezien?</h2><p>Bij elk product staat een knop <b>Klopt niet?</b>. Daarmee meld je met één tik een verkeerde prijs of een product dat niet klopt. Ik kijk elke melding na. Je kunt ook mailen naar <a href="mailto:info@boodschappenvergelijk.nl">info@boodschappenvergelijk.nl</a>.</p>
<p><a href="/over/">Over deze site</a> · <a href="/goedkoopste-supermarkt/">Goedkoopste supermarkt</a> · <a href="/privacy/">Privacy</a></p>''').replace(f"{_nprod:,}", f"{_nprod:,}".replace(",", "."))
_zfaq = [("Waarom staan Nettorama, Picnic en Crisp er niet bij?", "Nettorama heeft geen webwinkel; daarvan tonen we alleen de aanbiedingen uit de weekfolder, met het label 'Folderaanbieding'. Picnic en Crisp tonen hun prijzen alleen in hun eigen app, na inloggen. Zonder openbare prijzen kunnen we niet eerlijk vergelijken. Wel vergelijken we hun bezorgkosten en prijsniveau op de pagina 'Online boodschappen vergelijken'. Van Lidl tonen we alleen de aanbiedingen van deze week, met het label 'aanbieding'. Lidl zet de gewone prijzen van de meeste boodschappen niet online."), ("Krijgt Boodschappenvergelijk geld van supermarkten?", "Alleen via links met 'Advertentie' erbij: bestel je daar iets, dan krijgen wij een vergoeding. Een hogere plek in de vergelijking is niet te koop. Ook onze andere site Bespaarvriend verdient aan sommige links."),
         ("Kan een supermarkt hoger in de lijst komen?", "Nee. De volgorde komt alleen uit de prijs per kilo, liter of stuk. Voor elke winkel gelden dezelfde regels."),
         ("Hoe vaak worden de prijzen bijgewerkt?", "Elke dag, automatisch. Aanbiedingen tellen alleen mee in de dagen dat ze geldig zijn.")]
schrijf("/zo-vergelijken-wij/", page("/zo-vergelijken-wij/", "Zo vergelijken wij: goedkoopste eerst, zonder betaalde plekken", "Hoe Boodschappenvergelijk prijzen vergelijkt: elke dag nieuwe prijzen, prijs per kilo of liter, geen betaalde plekken en voor elke supermarkt dezelfde regels.",
    crumbs(("Over deze site", "/over/"), ("Zo vergelijken wij", None))[0] + "<h1>Zo vergelijken wij</h1><p class=\"lead\">Hoe we prijzen ophalen en vergelijken. En waarom geen supermarkt voorgaat.</p>", zvw + faq_html(_zfaq), [crumbs(("Over deze site", "/over/"), ("Zo vergelijken wij", None))[1], faq_ld(_zfaq),
      {"@context": "https://schema.org", "@type": "Article", "headline": "Zo vergelijken wij", "inLanguage": "nl-NL", "dateModified": datetime.date.today().isoformat(),
       "author": {"@type": "Person", "name": "Erik Beltman"}, "publisher": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/"}, "mainEntityOfPage": BASE + "/zo-vergelijken-wij/"}]))
made.append(("/zo-vergelijken-wij/", "0.6"))
privacy = '''<h2>Je boodschappenlijst</h2><p>Je lijst en je gekozen supermarkten worden alleen in je eigen browser bewaard. Ze worden niet naar ons verstuurd. Wis je je browsergegevens, dan is je lijst weg.</p>
<h2>Meldingen</h2><p>Zet je meldingen aan, dan bewaren we alleen wat nodig is om je een bericht te sturen: het anonieme adres dat je browser daarvoor maakt, de productnamen op je lijst en je gekozen supermarkten. Geen naam, geen e-mailadres. Zet je meldingen uit, dan wissen we dit meteen.</p>
<h2>Samen één lijst</h2><p>Deel je je lijst met je huisgenoot, dan bewaren we die lijst (per artikel de productnaam, winkel, link, prijs, aantal en of het is afgevinkt) onder een willekeurige code. Iedereen met de link kan de lijst zien en wijzigen; deel hem dus alleen met wie je vertrouwt. Geen naam, geen e-mailadres. Na 60 dagen zonder gebruik wissen we de lijst.</p><h2>Foto van kassabon of lijstje</h2><p>Kies je een foto, dan sturen we een verkleinde versie naar onze server en van daaruit naar Anthropic (het AI-model Claude), dat de boodschappen op de foto leest. Dat werkt ook voor handschrift. We bewaren de foto niet en zetten hem niet in logbestanden; Anthropic gebruikt hem niet om zijn AI te trainen. Om misbruik te voorkomen tellen we per dag hoeveel foto's er vanaf een verbinding komen, met een onomkeerbare code in plaats van het IP-adres. Lukt het lezen zo niet, dan wordt de tekst op je eigen toestel herkend met Tesseract (alleen gedrukte tekst); dat programma wordt dan eenmalig van cdn.jsdelivr.net geladen en de foto blijft op je toestel.</p><h2>E-mail bij aanbiedingen</h2><p>Meld je je aan voor e-mail, dan bewaren we je e-mailadres, de productnamen op je lijst, je gekozen supermarkten en de prijsalarmen die je zelf instelt (soort en maximale prijs). Je krijgt eerst een mail om te bevestigen; zonder bevestiging sturen we niets en wissen we je adres na 7 dagen. Je krijgt hoogstens één mail per dag, en alleen als er iets nieuws in de aanbieding is. Elke mail heeft een afmeldlink; afmelden wist je adres meteen. We gebruiken je adres nergens anders voor en verkopen het aan niemand. De mails versturen we via Brevo, een Europese maildienst die je adres alleen gebruikt om onze mail af te leveren.</p>
<h2>Supermarkten in de buurt</h2><p>Tik je op "Zoek winkels bij mij in de buurt", dan vraagt je browser eerst toestemming voor je locatie. Je locatie gaat dan alleen naar <a href="https://www.openstreetmap.org/" rel="noopener">OpenStreetMap</a> (via de openbare Overpass-dienst) om de supermarkten in de buurt op te zoeken. Wij krijgen je locatie niet en bewaren hem nergens. In je eigen browser onthouden we alleen welke winkels je aan hebt staan en waar de dichtstbijzijnde vestigingen zijn, zodat je er met één tik naartoe kunt navigeren. Tik je op Route, dan opent Google Maps; daar gelden de regels van Google.</p>
<h2>"Klopt niet?"</h2><p>Meld je dat een product of prijs niet klopt, dan bewaren we alleen het product, de winkel, wat er niet klopt en je toelichting. Om te zorgen dat één persoon niet steeds hetzelfde kan melden, maken we van je internetadres een onomkeerbare code die na hooguit een maand verloopt; je internetadres zelf bewaren we niet. Je kunt hooguit 5 meldingen per dag doen; wie die grens op 3 dagen in een maand haalt, kan de rest van die maand niets melden. Melden drie verschillende mensen hetzelfde product, dan laten we het tijdelijk weg tot we het hebben gecontroleerd. We gebruiken de meldingen alleen om fouten te verbeteren.</p>
<h2>Bezoekersstatistieken</h2><p>We tellen bezoeken met <a href="https://www.goatcounter.com/" rel="noopener">GoatCounter</a>. Dat gebruikt geen cookies en slaat geen persoonsgegevens op. We zien bijvoorbeeld hoeveel mensen de site bezoeken, welke pagina's populair zijn en naar welke producten wordt gezocht, maar nooit wie jij bent. Daarom hoef je ook geen cookiemelding weg te klikken.</p>
<h2>Cookies</h2><p>Deze site plaatst geen cookies. Klik je door naar een supermarkt, dan gelden daar de regels van die supermarkt. Klik je op een link met ‘Advertentie’, dan ga je via het partnernetwerk Awin. Awin kan een cookie plaatsen of je klik meten, zodat wij een vergoeding krijgen als je bestelt.</p>
<h2>Vragen</h2><p>Mail naar <a href="mailto:info@boodschappenvergelijk.nl">info@boodschappenvergelijk.nl</a>.</p>'''
schrijf("/privacy/", page("/privacy/", "Privacy: geen cookies, geen tracking | Boodschappenvergelijk", "Je boodschappenlijst blijft in je eigen browser. Geen cookies, geen persoonsgegevens, geen cookiemelding.",
    crumbs(("Privacy", None))[0] + "<h1>Privacy</h1><p class=\"lead\">Kort gezegd: geen cookies, zo min mogelijk gegevens, en je lijst blijft op je eigen apparaat. Alleen als je zelf je e-mailadres achterlaat, bewaren we dat.</p>", privacy))
made += [("/over/", "0.4"), ("/privacy/", "0.3")]

voorw = f'''<div class="panel"><h2 style="margin-top:0">Auteursrecht</h2>
<p>Alle inhoud van deze website (teksten, afbeeldingen, ontwerp, gegevens en broncode) is beschermd door het auteursrecht en/of het databankenrecht. Niets mag zonder voorafgaande schriftelijke toestemming worden verveelvoudigd, openbaar gemaakt of hergebruikt, ook niet geautomatiseerd (scrapen). Citeren mag met bronvermelding en een link naar deze website.</p>
<p>© {datetime.date.today().year} Boodschappenvergelijk – Erik Beltman. Alle rechten voorbehouden.</p></div>
<h2>Toestemming vragen</h2><p>Wil je iets van deze site gebruiken of overnemen? Vraag het eerst via <a href="mailto:info@boodschappenvergelijk.nl">info@boodschappenvergelijk.nl</a>. Je krijgt zo snel mogelijk antwoord.</p>
<h2>Wat valt hieronder</h2><p>De prijzen zelf komen van de webshops van de supermarkten. Wat van deze site is: de selectie en opbouw van die gegevens (de vergelijkingen, het boodschappenmandje, de prijsoverzichten en de prijsgeschiedenis), de teksten, de maaltijden, het ontwerp en de code.</p>
<p>Foto's van Wikimedia Commons zijn van hun makers. Ze vallen onder de licentie die bij de foto staat.</p>
<h2>Geen garantie</h2><p>We doen ons best om de prijzen kloppend te houden, maar fouten kunnen voorkomen. De prijs aan de kassa en de voorwaarden van de supermarkt zijn altijd leidend. Aan de informatie op deze site kun je geen rechten ontlenen.</p>
<h2>Links</h2><p>Links naar deze site zijn welkom, ook zonder toestemming.</p>'''
schrijf("/gebruiksvoorwaarden/", page("/gebruiksvoorwaarden/", "Auteursrecht en gebruiksvoorwaarden | Boodschappenvergelijk", "Alle inhoud van Boodschappenvergelijk is beschermd door het auteursrecht en het databankenrecht. Citeren mag met bronvermelding en een link.",
    crumbs(("Gebruiksvoorwaarden", None))[0] + "<h1>Auteursrecht en gebruiksvoorwaarden</h1><p class=\"lead\">Overnemen of publiceren mag alleen met schriftelijke toestemming. Citeren mag met bronvermelding en een link.</p>", voorw))
made += [("/gebruiksvoorwaarden/", "0.2")]

# ---------- Lidl-bon: bezoekers sturen een foto van hun Lidl-kassabon in, zodat er actuele Lidl-prijzen komen ----------
LIDLBON = """<div class="panel"><h2 style="margin-top:0">Help mee: scan je Lidl-bon</h2>
<p>Lidl zet de prijzen van de meeste boodschappen niet online. Daarom ontbreekt Lidl nog vaak in de vergelijking. Met een foto van je Lidl-kassabon komen die prijzen er wel op, voor iedereen.</p>
<ol class="kstap"><li>Leg de bon plat neer, met genoeg licht.</li><li>Maak een foto van de hele bon, met de datum erop.</li><li>Tik op de knop hieronder en kies de foto.</li></ol>
<p><label class="cta" for="lbfoto" style="cursor:pointer">📷 Foto van mijn Lidl-bon kiezen</label><input id="lbfoto" type="file" accept="image/*" capture="environment" hidden></p>
<p class="note" id="lbmsg" role="status">Alleen bonnen van Lidl van de laatste 30 dagen.</p><div id="lbuit"></div></div>
<h2>Wat gebeurt er met mijn bon?</h2>
<ul class="steunlijst"><li><b>De foto wordt niet bewaard.</b> Hij wordt alleen gelezen om de producten en prijzen eruit te halen.</li>
<li><b>We bewaren alleen</b> de datum van de bon en per product de naam en de prijs. Geen winkeladres, geen betaalgegevens, niets wat naar jou terugleidt.</li>
<li><b>Binnen een dag</b> staan de prijzen op de site, met de datum van de bon erbij. Na 60 dagen gaan ze er weer af, zodat er geen oude prijzen blijven staan.</li></ul>
<script>
(()=>{const $=id=>document.getElementById(id),eur=v=>"€ "+v.toFixed(2).replace(".",",");
async function klein(f){const i=await createImageBitmap(f,{imageOrientation:"from-image"}).catch(()=>createImageBitmap(f));const k=Math.min(1,2000/Math.max(i.width,i.height)),c=document.createElement("canvas");c.width=Math.round(i.width*k);c.height=Math.round(i.height*k);c.getContext("2d").drawImage(i,0,0,c.width,c.height);return c.toDataURL("image/jpeg",.85)}
$("lbfoto").addEventListener("change",async e=>{const f=e.target.files[0];if(!f)return;const m=$("lbmsg");m.textContent="Bon lezen… dit duurt ongeveer 10 seconden.";$("lbuit").innerHTML="";
try{const r=await fetch("/api/lidl-bon",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({beeld:await klein(f)})}),d=await r.json().catch(()=>({}));
if(!r.ok){m.textContent=d.fout||"Dat lukte niet. Probeer het nog eens.";return}
m.innerHTML=`<b>Dank je wel!</b> ${d.aantal} Lidl-prijzen van ${d.datum.split("-").reverse().join("-")} toegevoegd. Ze staan binnen een dag op de site. Nog een bon? Tik nog een keer op de knop.`;
$("lbuit").innerHTML='<div class="tblwrap"><table class="ptable"><tbody>'+d.regels.map(x=>`<tr><td>${x.naam.replace(/[<>&]/g,"")}</td><td class="p">${eur(x.prijs)}</td></tr>`).join("")+"</tbody></table></div>";
try{window.goatcounter&&goatcounter.count({path:"lidl-bon/ok/"+d.aantal,title:"Lidl-bon",event:true})}catch(x){}}
catch(x){m.textContent="Dat lukte niet. Controleer je internet en probeer het nog eens."}e.target.value=""})})();
</script>"""
# ---------- Kassabon scannen: uitleg + knop die de functie op de startpagina opent ----------
_kfaq = [("Kan ik mijn kassabon scannen om te zien waar het goedkoper is?", f"Ja. Maak een foto van je kassabon of boodschappenlijstje; de site leest de producten en zet ze op je lijst. Daarna zie je per supermarkt wat je boodschappen kosten, bij {AANTAL} supermarkten."),
         ("Werkt het ook met een handgeschreven lijstje?", "Ja, ook handgeschreven lijstjes worden gelezen. Kijk de lijst na het scannen even na: afkortingen op een kassabon worden niet altijd goed herkend."),
         ("Wordt mijn foto bewaard?", "Nee. De foto wordt alleen gebruikt om de tekst te lezen en daarna niet bewaard. Je hebt geen account nodig."),
         ("Kost het iets?", "Nee, scannen en vergelijken is gratis.")]
ch, cld = crumbs(("Kassabon scannen", None))
schrijf("/kassabon-scannen/", page("/kassabon-scannen/", "Kassabon scannen en vergelijken: waar ben je goedkoper uit?",
    f"Scan je kassabon of boodschappenlijstje en zie direct bij welke van de {AANTAL} supermarkten je boodschappen het goedkoopst zijn. Gratis, zonder account.",
    ch + f'<h1>Kassabon scannen en vergelijken</h1><p class="lead">Maak een foto van je kassabon of lijstje. Wij zetten de producten op je boodschappenlijst en laten zien wat dezelfde boodschappen kosten bij {AANTAL} supermarkten.</p>'
    '<p><a class="cta" href="/?scan=1">📷 Scan je kassabon</a></p>',
    '<h2>Zo werkt het</h2><ol><li>Tik op <b>Scan je kassabon</b> en maak een foto (of kies er een uit je fotoalbum).</li><li>De producten verschijnen in een lijstje. Klopt er iets niet, pas het dan aan.</li>'
    '<li>Tik op <b>Zet alles op mijn lijst</b>. Je ziet meteen per supermarkt wat je totaal kost en waar je het meest bespaart.</li></ol>'
    '<p class="note">Werkt met kassabonnen van alle supermarkten en met handgeschreven lijstjes. Lidl-klant? Met <a href="/lidl-bon/">je Lidl-bon</a> help je ook anderen, want Lidl zet de meeste prijzen niet online.</p>'
    + faq_html(_kfaq), [cld, {"@context": "https://schema.org", "@type": "HowTo", "name": "Kassabon scannen en prijzen vergelijken",
        "step": [{"@type": "HowToStep", "position": 1, "text": "Maak een foto van je kassabon of boodschappenlijstje."}, {"@type": "HowToStep", "position": 2, "text": "Controleer de herkende producten."},
                 {"@type": "HowToStep", "position": 3, "text": "Zet alles op je lijst en zie per supermarkt wat je boodschappen kosten."}]}, faq_ld(_kfaq)]))
made.append(("/kassabon-scannen/", "0.6"))
# ---------- Voorraad bijhouden (uitlegpagina bij de voorraadfunctie) ----------
exec(open(os.path.join(ROOT, "scripts", "voorraad.py")).read())

# ---------- Ingrediëntenscanner: streepjescode scannen, ingrediënten/allergenen/E-nummers (Open Food Facts / Open Beauty Facts) ----------
import ingredienten_scanner as _isc
ch, cld = crumbs(("Ingrediëntenscanner", None))
schrijf("/ingredienten-scanner/", page("/ingredienten-scanner/", "Ingrediëntenscanner: scan eten en verzorgingsproducten",
    "Scan de streepjescode van eten, drinken, shampoo of crème en zie direct de ingrediënten, allergenen, E-nummers en Nutri-Score. Gratis, zonder account.",
    ch + _isc.HEAD + _isc.js(), _isc.BODY + faq_html(_isc.FAQ),
    [cld, {"@context": "https://schema.org", "@type": "WebApplication", "name": "Ingrediëntenscanner", "url": BASE + "/ingredienten-scanner/", "applicationCategory": "UtilitiesApplication",
           "operatingSystem": "Alle (in de browser)", "inLanguage": "nl-NL", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
           "description": "Scan de streepjescode van eten of een verzorgingsproduct en zie ingrediënten, allergenen, E-nummers en Nutri-Score."}, faq_ld(_isc.FAQ)],
    extra_css=_isc.CSS))
made.append(("/ingredienten-scanner/", "0.7"))

schrijf("/lidl-bon/", page("/lidl-bon/", "Help mee: scan je Lidl-bon | Boodschappenvergelijk", "Lidl zet de meeste prijzen niet online. Met een foto van je Lidl-kassabon komen ze wel in de vergelijking, voor iedereen. De foto wordt niet bewaard.",
    crumbs(("Lidl-bon scannen", None))[0] + "<h1>Help mee: scan je Lidl-bon</h1><p class=\"lead\">Zo komen de echte Lidl-prijzen in de vergelijking. Het kost je een halve minuut.</p>", LIDLBON))
made += [("/lidl-bon/", "0.4")]

# ---------- in de media ----------
HVN_URL = "https://www.hartvannederland.nl/advies-en-tips/kopen-besparen/videos/goedkoop-boodschappen-doen-erik-bouwt-vergelijker"
OOST_URL = "https://www.oost.nl/nieuws/3720144/rijssenaar-erik-beltman-rekent-af-met-dure-boodschappen-in-vergelijkingswebsite"
media = f"""<h2>Radio Oost: Bij Oost in de middag</h2>
<p>Op maandag 16 november 2026 was Erik te gast bij <b>Bij Oost in de middag</b> op Radio Oost. Hij vertelde waarom hij de site bouwde: alles wordt duurder, en er zijn meer mensen met een kleine portemonnee dan met een grote.</p>
<figure class="mediaclip"><video controls playsinline preload="none" poster="/media/radio-oost.jpg" width="720" height="1280"><source src="/media/radio-oost.mp4" type="video/mp4">Je browser kan deze video niet afspelen.</video>
<figcaption>Fragment: Radio Oost (RTV Oost), 16 november 2026. Met toestemming gebruikt.</figcaption></figure>
<p>Lees ook het artikel van RTV Oost: <a href="{OOST_URL}" target="_blank" rel="noopener">Rijssenaar Erik Beltman rekent af met dure boodschappen</a>.</p>
<h2>Hart van Nederland</h2>
<p>Hart van Nederland maakte een reportage over Erik en de vergelijker. Na de uitzending kwamen er op één dag meer dan 24.000 bezoekers naar de site.</p>
<p><a class="btn" href="{HVN_URL}" target="_blank" rel="noopener">▶ Bekijk de uitzending</a></p>
<h2>Voor journalisten</h2>
<div class="panel"><ul>
<li>Boodschappenvergelijk (boodschappenvergelijk.nl) vergelijkt elke dag de prijzen en aanbiedingen van {AANTAL} supermarkten.</li>
<li>Gratis, zonder account en zonder geld van supermarkten.</li>
<li>Gemaakt door Erik Beltman uit Rijssen, naast zijn gewone baan.</li>
</ul>
<p>Vragen of een interview? Mail naar <a href="mailto:info@boodschappenvergelijk.nl">info@boodschappenvergelijk.nl</a>.</p></div>"""
schrijf("/in-de-media/", page("/in-de-media/", "In de media: Radio Oost en Hart van Nederland | Boodschappenvergelijk", "Boodschappenvergelijk was te zien bij Hart van Nederland en te horen op Radio Oost. Bekijk de uitzending, luister het fragment en lees het artikel.",
    crumbs(("In de media", None))[0] + "<h1>In de media</h1><p class=\"lead\">Bekend van Hart van Nederland en RTV Oost.</p>", media,
    extra_css=".mediaclip{margin:16px 0 20px}.mediaclip video{display:block;width:100%;max-width:360px;height:auto;border-radius:18px;background:#000}.mediaclip figcaption{font-size:14px;color:var(--muted);margin-top:8px}"))
made += [("/in-de-media/", "0.4")]

# ---------- nieuwsbrief ----------
_nb_winkels = "".join(f'<label class="nbw"><input type="checkbox" name="w" value="{w}"> {n}</label>' for w, n in [("ah","Albert Heijn"),("jumbo","Jumbo"),("lidl","Lidl"),("aldi","Aldi"),("plus","PLUS"),("dirk","Dirk"),("hoogvliet","Hoogvliet"),("dekamarkt","DekaMarkt"),("vomar","Vomar"),("spar","SPAR"),("poiesz","Poiesz")])
nieuwsbrief = f"""<div class="panel"><h2 style="margin-top:0">📬 De beste aanbiedingen in je mail</h2>
<p>Elke maandag (of als je wilt elke ochtend) een korte mail met de aanbiedingen met de grootste korting. Alleen boodschappen. Afmelden kan met één klik onderaan elke mail.</p>
<form id="nbform" class="nbform" novalidate>
<label for="nbmail"><b>Je e-mailadres</b></label><input id="nbmail" type="email" autocomplete="email" required placeholder="naam@voorbeeld.nl">
<fieldset><legend><b>Hoe vaak?</b></legend><label><input type="radio" name="nieuws" value="week" checked> Elke maandag</label> <label><input type="radio" name="nieuws" value="dag"> Elke ochtend</label></fieldset>
<fieldset><legend><b>Bij welke supermarkt(en) doe je boodschappen?</b> <span class="small">Dan krijg je alleen hún aanbiedingen. Niets aangevinkt = alle supermarkten.</span></legend><div class="nbwinkels">{_nb_winkels}</div></fieldset>
<button class="btn" type="submit">Aanmelden</button><p id="nbuit" class="small" role="status" aria-live="polite"></p></form></div>
<h2>Wat krijg je?</h2><ul><li>Hoogstens 12 aanbiedingen met de grootste korting, hoogstens 3 per winkel.</li><li>Met de prijs, de oude prijs en tot wanneer de actie loopt.</li><li>Een link naar <a href="/aanbiedingen/">alle aanbiedingen vergeleken</a>.</li></ul>
<h2>Liever een mail over je eigen lijst?</h2><p>Zet producten op <a href="/#lijst">je boodschappenlijst</a> en zet daar de e-mailmeldingen aan. Dan krijg je een mail als iets van jouw lijst in de aanbieding is.</p>
<h2>Privacy</h2><p>We bewaren alleen je e-mailadres en je keuzes, nergens anders voor gebruikt en nooit gedeeld. Na afmelden wissen we alles. Meer in de <a href="/privacy/">privacyverklaring</a>.</p>
<script>
(function(){{var f=document.getElementById("nbform"),u=document.getElementById("nbuit");
try{{var mw=JSON.parse(localStorage.getItem("mijn-winkel")||"null");if(mw){{var c=f.querySelector("input[name=w][value='"+mw+"']");if(c)c.checked=true}}}}catch(x){{}}
f.addEventListener("submit",async function(e){{e.preventDefault();var m=document.getElementById("nbmail").value.trim();
if(!/^[^\\s@]+@[^\\s@]+\\.[a-z]{{2,}}$/i.test(m)){{u.textContent="Vul een geldig e-mailadres in.";return}}
var n=(f.querySelector("input[name=nieuws]:checked")||{{}}).value||"week",w=[].slice.call(f.querySelectorAll("input[name=w]:checked")).map(function(x){{return x.value}});
u.textContent="Even geduld…";
try{{var r=await fetch("/api/email",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{email:m,nieuws:n,winkels:w,termen:[]}})}}),j=await r.json();
if(j.status==="wacht")u.textContent="Bijna klaar! We hebben je een mail gestuurd. Tik op de knop in die mail om je aanmelding te bevestigen.";
else if(j.status==="bevestigd")u.textContent="Gelukt: je krijgt de nieuwsbrief vanaf nu.";
else u.textContent=j.fout||"Dat lukte niet. Probeer het later nog eens.";}}catch(x){{u.textContent="Dat lukte niet. Controleer je internetverbinding."}}}});}})();
</script>"""
schrijf("/nieuwsbrief/", page("/nieuwsbrief/", "Nieuwsbrief: de beste aanbiedingen in je mail | Boodschappenvergelijk", "Elke ochtend of elke maandag de supermarktaanbiedingen met de grootste korting in je mail. Gratis, afmelden met één klik.",
    crumbs(("Nieuwsbrief", None))[0] + "<h1>Nieuwsbrief</h1><p class=\"lead\">Gratis de beste supermarktaanbiedingen in je mail, elke ochtend of elke maandag.</p>", nieuwsbrief))
made += [("/nieuwsbrief/", "0.5")]

# ---------- complete maaltijden ----------
exec(open(os.path.join(ROOT, "scripts", "bouw_maaltijden.py")).read())

# ---------- startpagina ----------
app = open(os.path.join(ROOT, "site", "index.html")).read()
pop = ["halfvolle melk", "eieren", "jonge kaas", "pindakaas", "hagelslag", "volkoren brood", "koffiebonen", "bananen", "kipfilet", "gehakt", "spaghetti", "rijst", "coca cola", "chips", "toiletpapier", "wasmiddel", "roomboter", "aardappelen", "tomaten", "olijfolie"]
pop = [t for t in pop if t in PICKED]
faq = [("Welke supermarkt is het goedkoopst?", f"In {MAAND} is {nm(PAK[0]['si'])} het goedkoopst voor een vast boodschappenmandje van {len(PAKTERMEN)} producten ({eur(PAK[0]['tot'])}), gevolgd door {nm(PAK[1]['si'])} ({eur(PAK[1]['tot'])})." if len(PAK) > 1 else "Dat verschilt per product. Zoek je boodschappen op en zie het meteen."),
       # Zoekvragen als "supermarkt prijzen vergelijken" en "prijsvergelijking supermarkten" (startpagina nu op plek 50-80): leg in die woorden uit hoe het werkt.
       ("Hoe vergelijk je supermarktprijzen?", f"Zoek een product op of zet je boodschappenlijst erin. Je ziet dan per supermarkt het voordeligste vergelijkbare product, met de prijs per kilo, liter of stuk, en het totaal van je hele lijst per supermarkt. Zo vergelijk je de prijzen van {AANTAL} supermarkten in één keer, inclusief de aanbiedingen van deze week."),
       ("Welke supermarkten kun je vergelijken?", "Op dit moment: " + ", ".join(NAMEN[s] + ("" if s in ACTIEF and s != "lidl" else " (vooral aanbiedingen)" if s == "lidl" else " (alleen aanbiedingen)") for s in sorted(set(ACTIEF) | {o["s"] for o in NU_GELDIG if o.get("s") in NAMEN}, key=lambda s: NAMEN[s].lower()) if s in NAMEN) + "."),
       # Search Console (dec 2026): lange vragen als "bestaat er een app die automatisch de goedkoopste supermarkt kiest" en "beste app om je boodschappenbudget te verlagen" (plek 4-6).
       ("Is er een app die automatisch de goedkoopste supermarkt kiest?", "Ja, dat doet Boodschappenvergelijk. Zet je boodschappen op je lijst en je ziet het totaal van die lijst per supermarkt, met de goedkoopste bovenaan. Zo kun je alles bij één winkel halen, zonder langs meerdere supermarkten te rijden. Het werkt in de browser van je telefoon of computer en je kunt het als app op je beginscherm zetten."),
       ("Is Boodschappenvergelijk gratis?", "Ja. Er is geen account nodig."),
       ("Waarom staan Nettorama, Picnic en Crisp er niet bij?", "Nettorama heeft geen webwinkel; daarvan tonen we alleen de aanbiedingen uit de weekfolder, met het label 'Folderaanbieding'. Picnic en Crisp tonen hun prijzen alleen in hun eigen app, na inloggen. Zonder openbare prijzen kunnen we niet eerlijk vergelijken. Wel vergelijken we hun bezorgkosten en prijsniveau op de pagina 'Online boodschappen vergelijken'. Van Lidl tonen we alleen de aanbiedingen van deze week, met het label 'aanbieding'. Lidl zet de gewone prijzen van de meeste boodschappen niet online."),
       ("Hoe actueel zijn de prijzen?", "De prijzen en aanbiedingen worden elke dag automatisch opgehaald van de webshops van de supermarkten. De prijs aan de kassa is leidend."),
       *([("Hoe vergelijk ik kerstboodschappen en gourmetpakketten?", "Op de kerstpagina staan kant-en-klare kerstmenu's (luxe, budget en gourmet) met de totaalprijs per supermarkt; met één tik zet je alle ingrediënten op je lijst. Luxe producten zoals rollade, hertenbiefstuk en gourmetschotels vergelijken we op prijs per kilo, zodat een grote en een kleine verpakking eerlijk naast elkaar staan. Tijdelijke kerstproducten en kerstaanbiedingen tellen mee zolang ze in de webshop staan.")] if "11-15" <= VANDAAG[5:] <= "12-26" else []),
       ("Kan ik mijn voorraad thuis bijhouden?", "Ja. Onder je boodschappenlijst staat 'Mijn voorraad thuis'. Vul per product in hoeveel je hebt en hoeveel je minimaal in huis wilt hebben. Komt iets onder het minimum, dan zie je bij het openen van de site een melding en zet je het in één tik op je lijst. Met 'Samen één lijst' delen jullie ook de voorraad."),
       ("Welke online supermarkt bezorgt het goedkoopst?", "Dat hangt af van de prijs van de producten én de bezorgkosten. Op de pagina Online boodschappen vergelijken staan Albert Heijn, Jumbo, PLUS, Hoogvliet, Picnic en Crisp naast elkaar, met bezorgkosten, minimumbedrag en abonnementen, elke dag bijgewerkt."),
       ("Blijft mijn boodschappenlijst bewaard?", "Ja, je lijst wordt bewaard in je eigen browser. Kom je terug, dan zie je meteen welke producten goedkoper of duurder zijn geworden en wat er in de aanbieding is.")]
# Een paar veelgezochte producten direct zichtbaar (één rustige rij), met één tik naar de vergelijking.
_KERSTTIJD = "11-15" <= VANDAAG[5:] <= "12-26"
# In de kerstweken: eerst een paar kerstproducten (laat zien dat seizoensproducten ook meedoen), daarna de vaste toppers.
_popchips_t = [t for t in (["rollade", "gourmetschotel", "stoofperen", "roomboter"] if _KERSTTIJD else []) + ["halfvolle melk", "eieren", "kipfilet", "koffiebonen", "jonge kaas", "pindakaas", "wasmiddel", "toiletpapier"] if t in PICKED][:8]
# Blokken onder de zoekbalk als uitklapmenu: alleen de titel in beeld, tik voor uitleg en link.
def _nwklap(titel, tekst, href, knop, onclick="", label="NIEUW", klas="nieuwblok", extra=""):
    return (f'<details class="seizoenblok {klas} nwklap"><summary>' + (f'<span class="nwlabel">{label}</span>' if label else "") + f'<b>{titel}</b></summary>'
            f'<p>{tekst}</p><a class="nwga" href="{href}"{onclick}>{knop} →</a>{extra}</details>')
# Kerstblok direct onder de zoekbalk (15 nov t/m 26 dec): de kant-en-klare kerstmenu's met hun laagste totaalprijs.
KERSTBLOK = _nwklap("🎄 Kerstdiner vergelijken",
                    " · ".join(f"{m['naam']} vanaf {eur(m['res'][0]['tot'])}" for m in KERSTMENUS) + " (4 personen). In één tik op je lijst.",
                    "/kerst/#kerstmenus", "Bekijk de kerstmenu's", label="", klas="kerstklap") if _KERSTTIJD and KERSTMENUS else ""
# Na kerst (27 t/m 31 dec): zelfde plek, nu oud en nieuw, met de goedkoopste oliebollen van vandaag.
_OUDNIEUWTIJD = "12-27" <= VANDAAG[5:] <= "12-31"
if _OUDNIEUWTIJD and not KERSTBLOK:
    _obk = PICKED.get("oliebollen") or []
    if _obk:
        _obsi, _obp = _obk[0]; _obpu = per(*toon_unit(_obp))
        _obt = f"Goedkoopste oliebollen: {eur(eff(_obp))} bij {esc(nm(_obsi))}" + (f" ({_obpu})" if _obpu else "") + ". Ook appelflappen, champagne, krat bier en borrelhapjes per supermarkt."
    else:
        _obt = "Oliebollen, appelflappen, champagne, krat bier en borrelhapjes per supermarkt naast elkaar."
    KERSTBLOK = _nwklap("🎆 Oud en nieuw vergelijken", _obt, "/oud-en-nieuw/", "Bekijk oud en nieuw", label="", klas="kerstklap")
# Bezorgkosten voor de boodschappenlijst op de startpagina (knop "Laten bezorgen").
try:
    _bzd = {}
    for _x in json.load(open(os.path.join(ROOT, "data", "online-bezorgen.json")))["winkels"]:
        if _x.get("id"): _bzd[_x["id"]] = {"lo": _x["kosten_bij75"][0], "min": _x["minimum"], "app": _x["app"]}
        elif _x["naam"] == "Picnic": _bzd["picnic"] = {"f": _x["prijsfactor"], "min": _x["minimum"], "app": _x["app"]}
    BEZORGDATA = json.dumps(_bzd, ensure_ascii=False)
except Exception as _e:
    print("Bezorgdata niet geladen:", _e); BEZORGDATA = "null"
# NIEUW-blok op de startpagina (tot en met 31 januari 2027): weekmenu binnen je budget, met budget en personen direct invulbaar (staat standaard open).
NIEUWBLOK = ('<details class="seizoenblok nieuwblok wbfoto nwklap" open><summary><span class="nwlabel">NIEUW</span><b>Weekmenu binnen je budget</b></summary>'
             '<p>Schuif naar je weekbedrag. Je krijgt een menu met boodschappenlijst dat erbinnen past.</p>'
             '<form class="nwform" action="/weekbudget/" method="get"><label class="nwbud">Budget per week <output id="nwb">€ 80</output><input type="range" name="b" min="20" max="250" step="5" value="80" oninput="nwb.textContent=\'€ \'+value;style.setProperty(\'--p\',(value-20)/2.3+\'%\')"></label>'
             + '<label class="nwper">Personen<select name="v">' + "".join(f'<option{" selected" if n_ == 2 else ""}>{n_}</option>' for n_ in range(1, 9))
             + '</select></label><button type="submit" class="btn">Maak mijn weekmenu</button></form></details>') if VANDAAG <= "2027-01-31" else ""
POPCHIPS = ('<nav class="popchips" aria-label="Vaak gezocht"><span class="popk">Vaak gezocht:</span>' + "".join(f'<a href="/vergelijk/{slug(t)}/">{esc(cap(t))}</a>' for t in _popchips_t) + '</nav>') if _popchips_t else ""
snel = ('<details class="subblok pop"><summary><h2 class="subnaam">Populair</h2></summary><div class="subin"><ul class="links">' + "".join(f'<li><a href="/vergelijk/{slug(t)}/">{esc(cap(t))}</a></li>' for t in pop) + '<li><a href="/vergelijk/">Alle producten</a></li></ul></div></details>')
seo = (f'<section class="wrap seo" aria-labelledby="sh"><div class="seokaart"><h2 id="sh">Boodschappen vergelijken bij {AANTAL} supermarkten</h2>'
       + '<ul class="seowinkels">' + "".join(f'<li>{esc(NAMEN[s])}' + ('' if s in ACTIEF else ' <small>(alleen acties)</small>') + '</li>' for s in sorted(set(ACTIEF) | {o["s"] for o in NU_GELDIG if o.get("s") in NAMEN}, key=lambda s: NAMEN[s].lower()) if s in NAMEN) + '</ul>'
       + (f'<a class="seowinnaar" href="/goedkoopste-supermarkt/"><span>🏆 Goedkoopst in {MAAND.split()[0]}</span><b>{esc(nm(PAK[0]["si"]))}</b><small>daarna {esc(nm(PAK[1]["si"]))} en {esc(nm(PAK[2]["si"]))} →</small></a>' if len(PAK) > 2 else "")
       + '</div>'
       + faq_html(faq) + "</section>")
ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Boodschappenvergelijk", "alternateName": ["Boodschappenvergelijk.nl", "Goedkope Boodschappen", "Boodschappenvergelijker", "Boodschappen vergelijken"], "url": BASE + "/", "inLanguage": "nl-NL",
       "potentialAction": {"@type": "SearchAction", "target": BASE + "/?q={search_term_string}", "query-input": "required name=search_term_string"}},
      {"@context": "https://schema.org", "@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/", "logo": BASE + "/icons/icon-512.png", "email": "info@boodschappenvergelijk.nl",
       "founder": {"@type": "Person", "name": "Erik Beltman"}, "sameAs": ["https://www.instagram.com/goedkopeboodschappen.nl/", "https://www.facebook.com/profile.php?id=1302002309673064"],
       "subjectOf": [{"@type": "NewsArticle", "headline": "Goedkoop boodschappen doen? Erik bouwt vergelijker", "url": HVN_URL, "publisher": {"@type": "Organization", "name": "Hart van Nederland"}, "datePublished": "2026-11-16"},
                     {"@type": "NewsArticle", "headline": "Rijssenaar Erik Beltman rekent af met dure boodschappen in vergelijkingswebsite", "url": OOST_URL, "publisher": {"@type": "Organization", "name": "RTV Oost"}, "datePublished": "2026-11-16"}]},
      {"@context": "https://schema.org", "@type": "WebApplication", "name": "Boodschappenvergelijk", "url": BASE + "/", "applicationCategory": "ShoppingApplication", "operatingSystem": "Alle (werkt in de browser, te installeren als app)",
       "inLanguage": "nl-NL", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
       "description": f"Vergelijk elke dag de prijzen en aanbiedingen van {AANTAL} Nederlandse supermarkten per product en per kilo, liter of stuk, en zie waar je boodschappenlijst het goedkoopst is.",
       "featureList": ["Prijzen vergelijken per product en per kilo, liter of stuk", "Boodschappenlijst met het totaal per supermarkt", "Kassabon of boodschappenlijstje scannen", "Aanbiedingen van deze week per supermarkt", "Complete maaltijden vergelijken voor 4 personen", "Prijsalarm per e-mail", "Goedkoopste supermarkt per stad"],
       "screenshot": BASE + "/icons/icon-512.png", "author": {"@type": "Person", "name": "Erik Beltman"}},
      faq_ld(faq)]
cats_app = [[c[0], c[1], [t for t in c[2] if t in PICKED], c[3]] for c in CATS if any(t in PICKED for t in c[2])]
# Prijslijst in twee delen, zodat de app snel start: eerst alle producten die bij een categorie horen (ongeveer de helft),
# daarna op de achtergrond de rest (voor zoeken naar bijzondere producten). producten.json zelf blijft ook bestaan.
_pd = json.load(open(os.path.join(OUT, "producten.json")))
_n = len(_pd["products"]); _kern = {i for i in range(_n) if id(prods[i]) in KERN}
json.dump({"stores": _pd["stores"], "products": [p_ for i, p_ in enumerate(_pd["products"]) if i in _kern], "totaal": _n},
          open(os.path.join(OUT, "producten-kern.json"), "w"), ensure_ascii=False, separators=(",", ":"))
json.dump({"products": [p_ for i, p_ in enumerate(_pd["products"]) if i not in _kern]},
          open(os.path.join(OUT, "producten-rest.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(len(_kern), "van", _n, "producten in producten-kern.json")
# Ook per winkel (p/<winkel>-kern.json en p/<winkel>-rest.json): de app laadt dan alleen de winkels die je aan hebt staan.
os.makedirs(os.path.join(OUT, "p"), exist_ok=True)
_per = {}
for i, p_ in enumerate(_pd["products"]): _per.setdefault((p_[0], i in _kern), []).append(p_)
_tel, _delen = {}, {}
# Elk deel hooguit DEEL producten: een telefoon leest zo'n stuk in één korte stap in, zonder te haperen.
DEEL = 2500
for si_, s_ in enumerate(_pd["stores"]):
    _delen[s_["id"]] = []
    for deel, k_ in (("kern", True), ("rest", False)):
        lst = _per.get((si_, k_), [])
        json.dump(lst, open(os.path.join(OUT, "p", f"{s_['id']}-{deel}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
        stukken = [lst[i:i + DEEL] for i in range(0, len(lst), DEEL)] or [[]]
        for k, st in enumerate(stukken):
            json.dump(st, open(os.path.join(OUT, "p", f"{s_['id']}-{deel}-{k}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
        _delen[s_["id"]].append(len(stukken))
    _tel[s_["id"]] = len(_per.get((si_, True), [])) + len(_per.get((si_, False), []))
json.dump({"stores": _pd["stores"], "n": _tel, "delen": _delen, "aanb": AANB_DELEN, "aanbUpd": _od.get("updated"), "aanbN": sum(1 for o in _od.get("offers", []) if (o.get("p") or 0) > 0 and (not o.get("t") or o.get("t") >= datetime.date.today().isoformat()))}, open(os.path.join(OUT, "winkels.json"), "w"), ensure_ascii=False, separators=(",", ":"))
# Prijzen per soort en winkel voor het weekoverzicht per mail (netlify/functions/weekoverzicht.mjs):
# {soort: {"w": {winkel: prijs}, "n": naam van het goedkoopste product, "s": winkel daarvan}}
_tp = {}
for t_, rows in PICKED.items():
    w = {stores[si]["id"]: round(eff(p_), 2) for si, p_ in rows if vergelijkbaar(t_, p_)}
    u = {stores[si]["id"]: round(vgl_unit(p_), 3) for si, p_ in rows if vergelijkbaar(t_, p_) and vgl_unit(p_) is not None}
    if w:
        si0, p0_ = rows[0]
        _tp[t_.lower()] = {"t": t_, "w": w, "u": u, "e": p0_[6] or "kg", "n": p0_[1], "s": stores[si0]["id"]}
json.dump({"dag": VANDAAG, "soorten": _tp}, open(os.path.join(OUT, "data", "termprijzen.json"), "w"), ensure_ascii=False, separators=(",", ":"))
# A-merken voor de app: eerste woord van de productnaam, bij minstens 3 supermarkten, en meestal vooraan (niet een gewoon woord).
_eerst, _overal, _win = {}, {}, {}
for _p in prods:
    _w = re.findall(r"[a-z0-9à-ÿ'&+-]+", _p[1].lower())
    if not _w: continue
    _eerst[_w[0]] = _eerst.get(_w[0], 0) + 1; _win.setdefault(_w[0], set()).add(stores[_p[0]]["id"])
    for _x in set(_w): _overal[_x] = _overal.get(_x, 0) + 1
AMERK = sorted(f for f, ws in _win.items() if not f[0].isdigit() and len(f) > 1 and len(ws) >= 3 and _eerst[f] / _overal[f] >= .7)
app = app.replace("{{AMERK}}", json.dumps(AMERK, ensure_ascii=False))
app = (app.replace("{{JAAR}}", str(datetime.date.today().year)).replace("{{EIWIT}}", json.dumps(EIWIT, ensure_ascii=False)).replace("{{VERFIJN}}", json.dumps(VERFIJN, ensure_ascii=False)).replace("{{VARIANT}}", json.dumps(VARIANT, ensure_ascii=False)).replace("{{VERSIE}}", VERSIE).replace("{{AANTAL}}", str(AANTAL)).replace("{{CATS}}", json.dumps(cats_app, ensure_ascii=False)).replace("{{KCAL}}", json.dumps({t: kcal_txt(t) for t in PICKED if kcal_txt(t)}, ensure_ascii=False)).replace("{{GROEPEN}}", json.dumps([gg for gg in GROEPEN if any(c[3] == gg[0] for c in cats_app)], ensure_ascii=False))
          .replace("{{LDJSON}}", json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")).replace("<!--SEO-->", seo).replace("<!--SNELLINKS-->", "").replace("<!--POPCHIPS-->", POPCHIPS).replace("<!--KERSTBLOK-->", NIEUWBLOK + KERSTBLOK).replace("/*BEZORGDATA*/null", BEZORGDATA).replace("<!--MAALTIJDEN-->", MAAL_HOME)
          .replace("{{AANDER}}", str(AANTAL - 6)).replace("bij 11 supermarkten", f"bij {AANTAL} supermarkten").replace("Vergelijk 11 winkels", f"Vergelijk {AANTAL} winkels"))
# Snelheid: de grote vaste tabellen in een apart bestand dat de browser bewaart (scheelt bij elk bezoek ~60 kB),
# en de prijsbestanden al laten binnenhalen terwijl de pagina nog laadt.
_data_regels = []
for _naam in ("CATS", "KCAL", "VARIANT", "AMERK", "VERFIJN"):
    _m = re.search(r"^const " + _naam + r"=.*;$", app, re.M)
    if _m: _data_regels.append(_m.group(0)); app = app[:_m.start()] + app[_m.end():]
if len(_data_regels) == 5:
    open(os.path.join(OUT, "appdata.js"), "w").write("\n".join(_data_regels) + "\n")
    app = app.replace('<div id="printsheet" aria-hidden="true"></div>\n', '<div id="printsheet" aria-hidden="true"></div>\n<script src="/appdata.js?v=' + quote(VERSIE) + '"></script>\n', 1)
else:
    print("LET OP: appdata niet gesplitst", len(_data_regels))
# Snelheid (Largest Contentful Paint): de tegels staan al in de HTML, zodat de pagina bij de eerste weergave compleet is.
# De app-scripts laden daarna (na het eerste beeld) en tekenen dezelfde tegels opnieuw: niets verspringt.
# Zelfde opbouw als quick() en seizoenTegels() in site/index.html; feestdata komen uit die JS, zodat ze gelijk blijven.
def _js_data(naam):
    m = re.search(r"\b" + naam + r"=\{([^}]*)\}", app)
    return {int(k): v for k, v in re.findall(r'(\d{4}):"(\d\d-\d\d)"', m.group(1))} if m else {}
def _pasen(y):
    a, b, c = y % 19, y // 100, y % 100; d, e = b // 4, b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i, k = c // 4, c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l) // 451
    return datetime.date(y, (h + l - 7 * m + 114) // 31, (h + l - 7 * m + 114) % 31 + 1)
def _volgend_feest():
    sk, ps, ch = _js_data("SUIKER"), _js_data("PESACH"), _js_data("CHANOEKA")
    vd = datetime.date.fromisoformat(VANDAAG); r = []
    for y in (vd.year, vd.year + 1):
        md = lambda t: datetime.date.fromisoformat(f"{y}-{t[y]}") if y in t else None
        r += [("/sinterklaas/", "🎁", "Sinterklaas", datetime.date(y, 12, 5)), ("/kerst/", "🎄", "Kerst", datetime.date(y, 12, 26)),
              ("/oud-en-nieuw/", "🎆", "Oud en nieuw", datetime.date(y, 12, 31)), ("/ramadan/", "🌙", "Ramadan", md(sk)),
              ("/pasen/", "🐣", "Pasen", _pasen(y) + datetime.timedelta(days=1)), ("/pesach/", "🫓", "Pesach", md(ps)),
              ("/bbq/", "🍖", "Barbecue", datetime.date(y, 8, 31)), ("/chanoeka/", "🕎", "Chanoeka", md(ch)), ("/vegan/", "🌱", "Veganuary", datetime.date(y, 1, 31))]
    r = sorted((x for x in r if x[3] and x[3] >= vd), key=lambda x: x[3])
    u, gezien = [], set()
    for x in r:
        if x[0] not in gezien: gezien.add(x[0]); u.append(x)
    return u
def _tegels():
    n = sum(1 for o in _ao if (not o.get("v") or o["v"] <= VANDAAG) and (not o.get("t") or o["t"] >= VANDAAG))
    fl = _volgend_feest(); f = fl[0] if fl else None
    _ft = lambda f: f'<a class="chip seizoen" href="{f[0]}"><span class="ic">{f[1]}</span>{f[2]}<small>boodschappen</small></a>'
    feest = _ft(f).replace("<small>boodschappen</small>", "") if f else ""
    # zelfde regel als tweedeFeest(): het feest daarna binnen 60 dagen krijgt de plek van Lunchtrommel
    _k = next((x for x in fl[1:] if x[0] == "/kerst/"), None) if fl and fl[0][0] != "/kerst/" else None
    _2 = _k or (fl[1] if len(fl) > 1 else None)
    tweede = _ft(_2) if _2 and (_2[3] - datetime.date.fromisoformat(VANDAAG)).days <= 60 else ""
    gr = [gg for gg in GROEPEN if any(c[3] == gg[0] for c in cats_app)]
    m = re.search(r"const CAT_VOLG=(\[.*?\]);", app); volg = json.loads(m.group(1)) if m else []
    idx = []
    for nmv in volg:
        if nmv == "DIEET": idx.append(-1); continue
        i = next((j for j, gg in enumerate(gr) if gg[0] == nmv), -1)
        if i >= 0: idx.append(i)
    idx += [i for i in range(len(gr)) if i not in idx]
    e = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    return ('<div class="start"><button type="button" class="chip hot" data-view="deals" aria-pressed="false"><span class="ic">🔥</span>Aanbiedingen<small>' + (f"{nlg(n)} acties deze week" if n else "deze week") + '</small></button>'
            '<a class="chip wm" href="/maaltijden/weekmenu/"><span class="ic">📅</span>Weekmenu<small>met boodschappenlijst</small></a></div>'
            '<div class="klaprij"><details class="subblok catklap"><summary><h2 class="subnaam">Categorieën</h2></summary><div class="subin"><div class="cats">' + feest + tweede.replace("<small>boodschappen</small>", "") +
            "".join('<a class="chip" href="/dieet/"><span class="ic">🥗</span>Dieet en leefstijl</a>' if i < 0 else
                    f'<button type="button" class="chip" data-view="{i}" aria-pressed="false"><span class="ic">{gr[i][1]}</span>{e(gr[i][0])}</button>' for i in idx) + "</div></div></details>" + snel + "</div>")
_leeg = '<div class="chips quick tegels" id="quick" role="group" aria-label="Categorieën"></div>'
if _leeg in app: app = app.replace(_leeg, _leeg[:-6] + _tegels() + "</div>", 1)
else: print("LET OP: tegels niet vooraf in de HTML gezet")
# De app zelf in een los bestand dat pas na het eerste beeld laadt (blokkeert de weergave niet meer, en de browser bewaart het).
_m = re.search(r'<script src="/appdata\.js\?v=[^"]*"></script>\s*<script>\n?(.*?)</script>\s*</body>', app, re.S)
if _m:
    open(os.path.join(OUT, "app.js"), "w").write(_m.group(1))
    _v = quote(VERSIE)
    # Snelheid (TBT): de app pas laden bij de eerste aanraking/toets/scroll, of als de browser na 3,5 s even niets te doen heeft.
    # Wie al een lijst heeft of met een zoekopdracht binnenkomt, krijgt hem meteen. Een tik op een tegel vóór de app er is,
    # wordt onthouden en daarna alsnog uitgevoerd; wat al in het zoekveld getypt is, wordt daarna alsnog gezocht.
    _lader = ('<script>(function(){var k=0,t=null,klaar=0,aan=0;function go(v){if(v&&v.type&&v.type!=="scroll")aan=1;if(k++)return;["/appdata.js?v=' + _v + '","/app.js?v=' + _v + '"].forEach(function(s,i){'
              'var e=document.createElement("script");e.src=s;e.async=false;if(i)e.onload=function(){klaar=1;if(aan||t)dispatchEvent(new Event("pointerdown"));var n=0;(function w(){var ok=0;try{ok=S.offers&&S.offers.length&&S.prods.length}catch(x){}'
              'if(!ok&&n++<80)return setTimeout(w,100);var q=document.getElementById("q");if(q&&q.value)q.dispatchEvent(new Event("input",{bubbles:true}));if(t){var x=document.querySelector(\'button[data-view="\'+t+\'"]\');t=null;if(x)x.click()}})()};document.body.appendChild(e)})}'
              'document.addEventListener("click",function(v){if(klaar)return;var b=v.target.closest&&v.target.closest("button[data-view]");if(b){t=b.getAttribute("data-view");v.preventDefault();v.stopPropagation();go(v)}},true);'
              '["pointerdown","touchstart","keydown","focusin"].forEach(function(n){addEventListener(n,go,{once:true,passive:true,capture:true})});addEventListener("scroll",go,{once:true,passive:true});'
              'try{var l=localStorage.getItem("lijst-v3"),m=localStorage.getItem("lijst-erbij");if((l&&l.length>4)||(m&&m.length>4)||location.search||location.hash)go()}catch(e){go()}'
              'setTimeout(function(){window.requestIdleCallback?requestIdleCallback(go,{timeout:2000}):go()},3500)})()</script>\n</body>')
    app = app[:_m.start()] + _lader + app[_m.end():]
else:
    print("LET OP: app-script niet apart gezet")
# Uitklapmenu rechtsboven, hetzelfde als op de andere pagina's (scripts/hoofdmenu.py; de seizoenslink staat daarin).
# Vóór het snoeien van de CSS hieronder, anders verdwijnt de opmaak van het menu.
assert app.count("<!--HOOFDMENU-->") == 1, "plek van het menu ontbreekt in site/index.html"
app = app.replace("<!--HOOFDMENU-->", hoofdmenu.menu(_menu_winkels())).replace("</header>", "</header>" + hoofdmenu.MENU_JS, 1)
# Startpagina: stijlblad direct in de HTML (geen apart verzoek dat het eerste beeld ophoudt; PageSpeed: renderblokkering).
_css = open(os.path.join(ROOT, "site", "stijl.css"), encoding="utf-8").read()
_css = re.sub(r"/\*.*?\*/", "", _css, flags=re.S); _css = re.sub(r"\s+", " ", _css); _css = re.sub(r"\s*([{};,>])\s*", r"\1", _css).replace(";}", "}").strip()
# Snelheid: onderdelen onder de vouw (maaltijden, uitleg, voettekst) pas opmaken als ze in beeld komen.
_css += ".wrap.maal,.wrap.seo,.foot{content-visibility:auto;contain-intrinsic-size:auto 900px}"
# Snelheid: alleen de CSS-regels die op de startpagina (of in de app-scripts) voorkomen. Een regel blijft staan zolang
# elke class en id in de selector ergens in de HTML of JavaScript van de startpagina staat; zo blijven ook klassen die
# de app later toevoegt werken.
def _css_snoei(css, bekend):
    uit, i, n = [], 0, len(css)
    def blok(j):  # index van de bijbehorende sluitaccolade
        d = 0
        for k in range(j, n):
            if css[k] == "{": d += 1
            elif css[k] == "}":
                d -= 1
                if d == 0: return k
        return n - 1
    while i < n:
        j = css.find("{", i)
        if j < 0: break
        sel = css[i:j].strip(); k = blok(j); inh = css[j + 1:k]
        if sel.startswith("@media") or sel.startswith("@supports"):
            binnen = _css_snoei(inh, bekend)
            if binnen: uit.append(sel + "{" + binnen + "}")
        elif sel.startswith("@"):
            uit.append(sel + "{" + inh + "}")
        else:
            houd = [x for x in sel.split(",") if all(t in bekend for t in re.findall(r"[.#]([A-Za-z_][\w-]*)", re.sub(r":not\([^)]*\)", "", x)))]
            if houd: uit.append(",".join(houd) + "{" + inh + "}")
        i = k + 1
    return "".join(uit)
try:
    _tekst = app + "".join(open(os.path.join(OUT, f_), encoding="utf-8").read() for f_ in ("app.js", "appdata.js") if os.path.exists(os.path.join(OUT, f_)))
    for f_ in ("installeer.js", "fout.js", "woordfilter.mjs"):
        for d_ in (OUT, os.path.join(ROOT, "site"), os.path.join(ROOT, "scripts")):
            if os.path.exists(os.path.join(d_, f_)): _tekst += open(os.path.join(d_, f_), encoding="utf-8").read(); break
    _bekend = set(re.findall(r"[A-Za-z_][\w-]*", _tekst))
    _voor = len(_css); _css = _css_snoei(_css, _bekend)
    print(f"startpagina-CSS: {_voor} -> {len(_css)} tekens")
except Exception as e:
    print("CSS snoeien overgeslagen:", e)
app, _n = re.subn(r'<link rel="stylesheet" href="/stijl\.css\?v=[^"]*">', lambda m: "<style>" + _css + "</style>", app, count=1)
if not _n: print("LET OP: stijl.css niet in de startpagina gezet")
# Maaltijdkaarten staan op de telefoon in een veegrij van ca. 80% breed: kleinere foto volstaat.
app = app.replace('sizes="(min-width: 760px) 270px, 94vw"', 'sizes="(min-width: 760px) 270px, (max-width: 700px) calc(80vw - 26px), 94vw"')
# Alleen het kleine winkelbestand vooraf; de grote prijsbestanden zouden de pagina zelf vertragen.
_pre = '<link rel="preload" href="/winkels.json" as="fetch" crossorigin>'
if _pre not in app: app = app.replace("</head>", _pre + "</head>", 1)
# Het weekbudget-blok met achtergrondfoto is op de telefoon het grootste element (LCP): foto vooraf laden.
# Vóór de ingevoegde CSS (± 75 kB), anders ontdekt de browser de foto pas aan het eind van de <head>.
# (Lettertypes ook vooraf laden is geprobeerd: Lighthouse lokaal 93 tegen 96, ze verdringen de foto. Dus niet.)
if "wbfoto" in app and "weekbudget-achtergrond.webp\" as=\"image\"" not in app:
    app = app.replace("<style>", '<link rel="preload" href="/maaltijden-foto/weekbudget-achtergrond.webp" as="image" type="image/webp" fetchpriority="high"><style>', 1)
# Carrouseltegel Zorgverzekering (vast in site/index.html): "Overstappen vóór 31 dec" klopt alleen in november en december
# (bespaarvriend.nl/zorgverzekering/: opzeggen uiterlijk 31 december). Daarna de titel van die pagina: premies van het jaar op een rij.
if VANDAAG[5:7] not in ("11", "12"):
    app = app.replace("<small>Overstappen vóór 31 dec</small>", f"<small>Premies {VANDAAG[:4]} op een rij</small>")
open(os.path.join(OUT, "index.html"), "w").write(app)
made.insert(0, ("/", "1.0"))

# ---------- Glutenvrij: alle producten met glutenvrij in de naam, per soort ----------
GV_SOORTEN = [  # (slug, naam, icoon, woorden in de productnaam)
    ("brood", "Glutenvrij brood", "🍞", ["brood", "bollen", "broodje", "desem", "baguette", "ciabatta", "bagel", "buns", "flatbread", "pita", "tijger", "volkoren", "meergranen"]),
    ("pasta", "Glutenvrije pasta", "🍝", ["pasta", "spaghetti", "penne", "fusilli", "macaroni", "lasagne", "tagliatelle", "farfalle", "tortellini", "ravioli", "gnocchi", "noedels", "mie"]),
    ("crackers", "Glutenvrije crackers en knäckebröd", "🍘", ["cracker", "knäcke", "knacke", "beschuit", "toast", "rijstwafel", "maiswafel", "grissin", "soepstengel", "cracotte"]),
    ("koek", "Glutenvrije koek, cake en snoep", "🍪", ["koek", "wafel", "cake", "brownie", "biscuit", "muffin", "cookie", "speculaas", "taart", "donut", "reep", "chocolade", "snoep", "drop", "gevuld", "croissant", "kaneel", "spekulatius", "lange vinger", "madeleine"]),
    ("ontbijt", "Glutenvrije ontbijtgranen", "🥣", ["muesli", "granola", "cornflakes", "havermout", "cereal", "crunch", "flakes", "pap", "ontbijt", "porridge", "oats"]),
    ("bakken", "Glutenvrij meel en bakmixen", "🥖", ["meel", "bloem", "mix", "bakmix", "paneermeel", "maizena", "deeg"]),
    ("diepvries", "Glutenvrije pizza en snacks", "🍕", ["pizza", "nugget", "schnitzel", "kroket", "bitterbal", "frikandel", "loempia", "snack", "burger", "quiche"]),
    ("sauzen", "Glutenvrije sauzen en ketjap", "🥫", ["ketjap", "saus", "tamari", "soja", "jus", "bouillon", "soep", "dressing", "mayonaise"]),
    ("bier", "Glutenvrij bier", "🍺", ["bier", "pils", "beer", "lager"]),
]
def _gv_soort(naam):
    n = naam.lower()
    for sl, _, _, ws in GV_SOORTEN:
        if any(w in n for w in ws): return sl
    return None
def _ut(p):
    u = eff_unit(p)
    if u is None or not p[6]: return ""
    return f"{eur(u)} per {dict(kg='kilo', l='liter', st='stuk').get(p[6], p[6])}"
GV_PER = {}
for p in prods:
    if not stores[p[0]].get("count") or not GV_RE.search(p[1]): continue
    sl = _gv_soort(p[1])
    if sl: GV_PER.setdefault(sl, []).append(p)
def _gv_sort(p):
    u = eff_unit(p); return (u if u is not None else 1e9, eff(p))
GV_LIJST = [(sl, nm_, ic) for sl, nm_, ic, _ in GV_SOORTEN if len({p[0] for p in GV_PER.get(sl, [])}) >= 2]
if GV_LIJST:
    totaal = sum(len(GV_PER[sl]) for sl, _, _ in GV_LIJST)
    def _rij(p, t):
        return (f'<tr><td><span class="shop">{esc(nm(p[0]))}</span> <a href="{esc(plink(p))}" rel="nofollow noopener" target="_blank" data-out="{stores[p[0]]["id"]}"><b>{esc(p[1])}</b></a>'
                f'<span class="sub">{esc(p[4] or "")}</span>{fout_knop(t, p[0], p)}{addbtn(p, t)}</td><td class="p">{tag(eff(p))}<span class="sub">{esc(_ut(p))}</span></td></tr>')
    for sl, naam_, ic in GV_LIJST:
        arr = sorted(GV_PER[sl], key=_gv_sort)
        best = {}
        for p in arr: best.setdefault(p[0], p)
        bestl = sorted(best.values(), key=_gv_sort)
        w = bestl[0]; n_w = len(best)
        path = f"/glutenvrij/{sl}/"
        title = f"{naam_} vergelijken: goedkoopst bij {nm(w[0])} ({MAAND})"
        desc = f"{len(arr)} producten {naam_.lower().replace('glutenvrij ', '').replace('glutenvrije ', '')} zonder gluten bij {n_w} supermarkten naast elkaar, op prijs per kilo. Nu het voordeligst: {w[1]} bij {nm(w[0])} voor {eur(eff(w))}. Prijzen van {DATUM}."
        ch, cld = crumbs(("Glutenvrij", "/glutenvrij/"), (naam_, None))
        head = ch + f'<h1>{ic} {esc(naam_)}: waar is het goedkoopst?</h1><p class="lead">{nlg(len(arr))} glutenvrije producten bij {n_w} supermarkten. Nu het goedkoopst: <b>{esc(w[1])}</b> bij <b>{esc(nm(w[0]))}</b>.</p>'
        faq = [(f"Waar koop je {naam_.lower()} het goedkoopst?", f"Op {DATUM} is {w[1]} bij {nm(w[0])} het voordeligst: {eur(eff(w))}" + (f" ({_ut(w)})" if _ut(w) else "") + "."),
               (f"Welke supermarkten verkopen {naam_.lower()}?", ", ".join(nm(si) for si in sorted(best, key=lambda si: _gv_sort(best[si]))) + "."),
               ("Hoe weet ik zeker dat het glutenvrij is?", "We tonen producten met glutenvrij of gluten free in de productnaam. Controleer bij coeliakie altijd het etiket en het glutenvrij-logo (de doorgestreepte aar).")]
        body = (f'<h2>Goedkoopst per supermarkt</h2><div class="tblwrap"><table class="ptable"><tbody>' + "".join(_rij(p, naam_) for p in bestl) + "</tbody></table></div>"
                + (f'<h2>Alle {len(arr)} producten</h2><div class="tblwrap"><table class="ptable"><tbody>' + "".join(_rij(p, naam_) for p in arr[:80]) + "</tbody></table></div>" if len(arr) > len(bestl) else "")
                + f'<p class="note">Bijgewerkt op {DATUM}. Prijzen van de webshops; lopende aanbiedingen tellen mee. Controleer bij een allergie altijd het etiket.</p>'
                + '<h2>Meer glutenvrij</h2><ul class="links">' + "".join(f'<li><a href="/glutenvrij/{s2}/">{i2} {esc(n2)}</a></li>' for s2, n2, i2 in GV_LIJST if s2 != sl)
                + '<li><a href="/maaltijden/glutenvrij/">🍽️ Glutenvrije maaltijden met prijs per supermarkt</a></li></ul>' + faq_html(faq))
        schrijf(path, page(path, title, desc, head, body, [cld, faq_ld(faq)], og_title=f"{naam_}: goedkoopst bij {nm(w[0])}"))
        made.append((path, "0.7"))
    # Verzamelpagina
    blok = ""
    for sl, naam_, ic in GV_LIJST:
        arr = sorted(GV_PER[sl], key=_gv_sort); w = arr[0]
        blok += f'<li><a href="/glutenvrij/{sl}/"><b>{ic} {esc(naam_)}</b></a> <span class="sub">{nlg(len(arr))} producten bij {len({p[0] for p in arr})} supermarkten · voordeligst: {esc(w[1])} bij {esc(nm(w[0]))}, {eur(eff(w))}</span></li>'
    perwinkel = {}
    for sl, _, _ in GV_LIJST:
        for p in GV_PER[sl]: perwinkel[p[0]] = perwinkel.get(p[0], 0) + 1
    ww = sorted(perwinkel.items(), key=lambda kv: -kv[1])
    title = f"Glutenvrije boodschappen: {totaal} producten vergeleken"
    desc = f"Glutenvrij brood, pasta, crackers, koek en meer: {totaal} producten zonder gluten bij {len(ww)} supermarkten naast elkaar, op prijs per kilo. Zie waar je glutenvrij het goedkoopst koopt. Prijzen van {DATUM}."
    ch, cld = crumbs(("Glutenvrij", None))
    head = ch + f'<h1>🌾 Glutenvrije boodschappen: waar is het goedkoopst?</h1><p class="lead">{totaal} glutenvrije producten bij {len(ww)} supermarkten. Glutenvrij is vaak duur. Hier zie je waar het het goedkoopst is.</p>'
    faq = [("Welke supermarkt heeft de meeste glutenvrije producten?", f"Online vinden we nu de meeste glutenvrije producten bij {nm(ww[0][0])} ({ww[0][1]}), gevolgd door {nm(ww[1][0])} ({ww[1][1]})." if len(ww) > 1 else ""),
           ("Hoe komen jullie aan deze producten?", f"We tonen alle producten met glutenvrij of gluten free in de productnaam uit de webshops van de supermarkten, bijgewerkt op {DATUM}. Groente, fruit, vlees en vis zijn van nature glutenvrij en staan hier niet apart."),
           ("Is dit geschikt bij coeliakie?", "Gebruik het als prijsvergelijking. Controleer bij coeliakie altijd het etiket en het glutenvrij-logo (de doorgestreepte aar).")]
    faq = [f for f in faq if f[1]]
    body = (f'<ul class="links gvlijst">{blok}</ul><h2>Glutenvrij per supermarkt</h2><ul class="links">' + "".join(f"<li>{esc(nm(si))}: {n} producten</li>" for si, n in ww) + "</ul>"
            + '<h2>Glutenvrij koken</h2><p><a href="/maaltijden/weekmenu-glutenvrij/">📅 Glutenvrij weekmenu</a>: 5 avondmaaltijden zonder gluten, samen ingekocht, met boodschappenlijst.</p><p><a href="/maaltijden/glutenvrij/">Glutenvrije maaltijden met prijs per supermarkt</a>: gewone avondmaaltijden zonder pasta, brood of bloem, met de goedkoopste winkel voor alle ingrediënten. In de app kun je ook bij elke categorie op <b>🌾 Alleen glutenvrij</b> tikken.</p>'
            + faq_html(faq) + '<a class="cta" href="/">Vergelijk je hele boodschappenlijst</a>')
    schrijf("/glutenvrij/", page("/glutenvrij/", title, desc, head, body, [cld, faq_ld(faq)], og_title="Glutenvrije boodschappen: waar is het goedkoopst?"))
    made.append(("/glutenvrij/", "0.8"))
    print(len(GV_LIJST), "glutenvrij-pagina's,", totaal, "producten")

# ---------- Eiwitrijk: wat kost 10 gram eiwit? ----------
SPORT = {"protein kwark", "protein yoghurt", "protein pudding", "protein drink", "proteine drink", "protein bar", "proteine reep", "eiwitreep", "whey", "proteine brood"}
PLANT = {"tofu", "tempeh", "edamame", "linzen", "rode linzen", "kikkererwten", "kidneybonen", "bruine bonen", "witte bonen", "zwarte bonen", "pindakaas", "pinda's", "amandelen",
         "cashewnoten", "walnoten", "sojadrink", "havermout", "quinoa", "spliterwten", "vegetarisch gehakt", "volkoren brood"}
_eiw = []
for t, g in EIWIT.items():
    if t not in PICKED: continue
    si, p = PICKED[t][0]
    u = vgl_unit(p) or eff_unit(p)
    if not u or not p[6]: continue
    pkg = u if p[6] in ("kg", "l") else (u / .06 if t in ("eieren", "scharreleieren", "vrije uitloop eieren") and p[6] == "st" else None)
    if not pkg: continue
    _eiw.append((pkg / g, t, g, si, p))  # euro per 10 gram eiwit = prijs per kilo / gram eiwit per 100 g
_eiw.sort()
if len(_eiw) >= 10:
    def _er(rij, i):
        c, t, g, si, p = rij
        soort = "sport" if t in SPORT else "plant" if t in PLANT else "dier"
        return (f'<tr{" class=win" if i == 0 else ""}><td><a href="/vergelijk/{slug(t)}/"><b>{esc(cap(t))}</b></a> <span class="lbl {"eiw" if soort == "sport" else "arm" if soort == "plant" else "gv"}">{"💪 sport" if soort == "sport" else "🌱 plantaardig" if soort == "plant" else "🥩 dierlijk"}</span>'
                f'<span class="sub">{esc(p[1])} ({esc(nm(si))}) · {str(g).replace(".", ",")} g eiwit per 100 g</span></td><td class="p"><b>{eur(c)}</b><span class="sub">per 10 g eiwit</span></td></tr>')
    top = _eiw[0]; sport = [r for r in _eiw if r[1] in SPORT]; plant = [r for r in _eiw if r[1] in PLANT]
    ch, cld = crumbs(("Eiwitrijk", None))
    faq = [("Wat is de goedkoopste eiwitbron?", f"Op {DATUM} is {top[1]} het voordeligst: {eur(top[0])} per 10 gram eiwit, bij {nm(top[3])}."),
           ("Zijn proteïneproducten duurder dan gewone eiwitbronnen?", (f"Meestal wel. De goedkoopste proteïne-sportproduct hier is {sport[0][1]} met {eur(sport[0][0])} per 10 gram eiwit; gewone producten als " + ", ".join(r[1] for r in _eiw[:3]) + f" kosten {eur(_eiw[0][0])} tot {eur(_eiw[2][0])}.") if sport else "Gewone producten als kwark, eieren en kipfilet zijn meestal goedkoper per gram eiwit dan speciale proteïneproducten."),
           ("Hoeveel eiwit heb je nodig?", "Volgens de Gezondheidsraad hebben volwassenen ongeveer 0,8 gram eiwit per kilo lichaamsgewicht per dag nodig. Sporters die spieren willen opbouwen, gebruiken vaak 1,2 tot 1,6 gram per kilo. Uit gewone voeding is dat meestal goed te halen."),
           ("Wat betekent het label Eiwitrijk?", "Volgens de Europese regels mag een product 'rijk aan eiwitten' heten als minstens 20% van de calorieën uit eiwit komt. Dat label tonen we bij de producten op deze site.")]
    head = ch + f'<h1>💪 Goedkoopste eiwitten: wat kost 10 gram eiwit?</h1><p class="lead">Per product de prijs voor 10 gram eiwit. Nu het goedkoopst: <b>{esc(top[1])}</b> voor {eur(top[0])} per 10 gram.</p>'
    body = (f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Product</th><th style="text-align:right">Prijs</th></tr></thead><tbody>' + "".join(_er(r, i) for i, r in enumerate(_eiw)) + "</tbody></table></div>"
            + f'<p class="note">Berekend met de goedkoopste verpakking per product op {DATUM} en gemiddelde eiwitwaarden per 100 gram (richtwaarden; per merk iets anders, kijk op het etiket). Eieren gerekend met 60 gram per ei.</p>'
            + '<h2>Proteïneproducten vergelijken</h2><p>Proteïnekwark, -pudding, -drinks, -repen en whey per supermarkt: <a href="/categorie/proteine-en-sportvoeding/">bekijk de categorie Proteïne en sportvoeding</a>. In de app kun je bij elke categorie op <b>💪 Alleen eiwitrijk</b> tikken.</p>'
            + '<h2>Eiwitrijk koken</h2><p><a href="/maaltijden/weekmenu-eiwitrijk/">📅 Eiwitrijk weekmenu</a>: 5 avondmaaltijden met minstens 30 gram eiwit per persoon, samen ingekocht. Of bekijk alle <a href="/maaltijden/eiwitrijk/">eiwitrijke maaltijden met prijs per supermarkt</a>.</p>'
            + faq_html(faq) + '<a class="cta" href="/">Zet eiwitrijke producten op je lijst</a>')
    schrijf("/eiwitrijk/", page("/eiwitrijk/", f"Goedkoopste eiwitten: prijs per 10 gram eiwit ({MAAND})", f"Wat kost 10 gram eiwit? Kipfilet, kwark, eieren, tonijn, linzen, whey en proteïnerepen vergeleken bij {AANTAL} supermarkten. Nu het goedkoopst: {top[1]} voor {eur(top[0])} per 10 g.", head, body, [cld, faq_ld(faq)], og_title="Goedkoopste eiwitten: wat kost 10 gram eiwit?"))
    made.append(("/eiwitrijk/", "0.8"))
    print("/eiwitrijk/:", len(_eiw), "producten, goedkoopst", top[1], eur(top[0]))

# ---------- Lactosevrij: alle producten met lactosevrij in de naam, per soort ----------
LV_SOORTEN = [("melk", "Lactosevrije melk en drinks", "🥛", ["melk", "drink", "chocomel", "karnemelk", "koffiemelk", "optimel", "fristi"]),
              ("yoghurt", "Lactosevrije yoghurt, kwark en vla", "🥣", ["yoghurt", "kwark", "vla", "skyr", "pudding", "toetje", "dessert", "mousse"]),
              ("kaas", "Lactosevrije kaas", "🧀", ["kaas", "gouda", "mozzarella", "plakken", "roomkaas", "smeerkaas", "geraspt"]),
              ("boter", "Lactosevrije boter en room", "🧈", ["boter", "room", "slagroom", "kookroom", "creme", "crème"]),
              ("zoet", "Lactosevrije koek, chocolade en ijs", "🍫", ["koek", "chocolade", "reep", "ijs", "cake", "wafel", "biscuit", "cereal", "céréal", "hagelslag"])]
def _lv_soort(naam):
    n = naam.lower()
    for sl, _, _, ws in LV_SOORTEN:
        if any(w in n for w in ws): return sl
    return "overig"
LV_PER = {}
for p in prods:
    if stores[p[0]].get("count") and LV_RE.search(p[1]): LV_PER.setdefault(_lv_soort(p[1]), []).append(p)
_lv_n = sum(len(v) for v in LV_PER.values())
if _lv_n >= 20:
    ch, cld = crumbs(("Lactosevrij", None))
    blok = ""
    for sl, naam_, ic, _ in LV_SOORTEN + [("overig", "Overige lactosevrije producten", "🛒", [])]:
        arr = sorted(LV_PER.get(sl, []), key=_gv_sort)
        if not arr: continue
        best = {}
        for p in arr: best.setdefault(p[0], p)
        blok += (f'<h2>{ic} {esc(naam_)}</h2><div class="tblwrap"><table class="ptable"><tbody>'
                 + "".join(f'<tr><td><span class="shop">{esc(nm(p[0]))}</span> <a href="{esc(plink(p))}" rel="nofollow noopener" target="_blank" data-out="{stores[p[0]]["id"]}"><b>{esc(p[1])}</b></a><span class="sub">{esc(p[4] or "")}</span>{addbtn(p, naam_)}</td><td class="p">{tag(eff(p))}<span class="sub">{esc(_ut(p))}</span></td></tr>' for p in arr[:25])
                 + "</tbody></table></div>")
    winkels_lv = sorted({p[0] for v in LV_PER.values() for p in v})
    faq = [("Is lactosevrij hetzelfde als glutenvrij?", "Nee. Lactose is de suiker in melk; gluten is een eiwit uit tarwe, rogge en gerst. Lactosevrij is belangrijk bij lactose-intolerantie, glutenvrij bij coeliakie. Een product kan het een zijn zonder het ander."),
           ("Welke supermarkten verkopen lactosevrije producten?", ", ".join(nm(si) for si in winkels_lv) + ". Arla, Melkan en de huismerken hebben de meeste."),
           ("Zit er lactose in kaas?", "Harde, belegen en oude kaas bevatten van nature bijna geen lactose; veel mensen met lactose-intolerantie kunnen die gewoon eten. Bij zachte kaas, melk en yoghurt is lactosevrij wel handig.")]
    head = ch + f'<h1>🥛 Lactosevrije boodschappen: waar is het goedkoopst?</h1><p class="lead">{nlg(_lv_n)} lactosevrije producten bij {len(winkels_lv)} supermarkten. Per soort van goedkoop naar duur.</p>'
    body = blok + f'<p class="note">Alle producten met lactosevrij in de naam, bijgewerkt op {DATUM}. Controleer bij een allergie altijd het etiket. In de app kun je bij elke categorie op <b>🥛 Alleen lactosevrij</b> tikken.</p>' + '<h2>Lactosevrij koken</h2><p><a href="/maaltijden/weekmenu-lactosevrij/">📅 Lactosevrij weekmenu</a> en alle <a href="/maaltijden/lactosevrij/">lactosevrije maaltijden met prijs per supermarkt</a>.</p>' + faq_html(faq) + '<p><a href="/glutenvrij/">Glutenvrije boodschappen vergelijken →</a></p>'
    schrijf("/lactosevrij/", page("/lactosevrij/", f"Lactosevrij vergelijken: {nlg(_lv_n)} producten bij {len(winkels_lv)} supermarkten", f"Lactosevrije melk, yoghurt, kaas, boter en meer: {nlg(_lv_n)} producten bij {len(winkels_lv)} supermarkten naast elkaar op prijs per liter of kilo. Prijzen van {DATUM}.", head, body, [cld, faq_ld(faq)]))
    made.append(("/lactosevrij/", "0.7"))
    print("/lactosevrij/:", _lv_n, "producten")

# ---------- Vegan: verzamelpagina en per soort een eigen pagina (zoals de gewone categorieën) ----------
if VG_LIJST:
    _vg_n = sum(len(VG_PER[sl]) for sl, _, _ in VG_LIJST)
    def _vrij(p, t):
        return (f'<tr><td><span class="shop">{esc(nm(p[0]))}</span> <a href="{esc(plink(p))}" rel="nofollow noopener" target="_blank" data-out="{stores[p[0]]["id"]}"><b>{esc(p[1])}</b></a>'
                f'<span class="sub">{esc(p[4] or "")}</span>{fout_knop(t, p[0], p)}{addbtn(p, t)}</td><td class="p">{tag(eff(p))}<span class="sub">{esc(_ut(p))}</span></td></tr>')
    _vg_maal = '<li><a href="/maaltijden/vegan/">🍽️ Vegan maaltijden met prijs per supermarkt</a></li>'
    for sl, naam_, ic in VG_LIJST:
        arr = sorted(VG_PER[sl], key=_gv_sort)
        best = {}
        for p in arr: best.setdefault(p[0], p)
        bestl = sorted(best.values(), key=_gv_sort); w = bestl[0]; n_w = len(best)
        path = f"/vegan/{sl}/"
        title = f"{naam_} vergelijken: goedkoopst bij {nm(w[0])} ({MAAND})"
        desc = f"{len(arr)} producten: {naam_.lower()} bij {n_w} supermarkten naast elkaar, op prijs per kilo of liter. Nu het voordeligst: {w[1]} bij {nm(w[0])} voor {eur(eff(w))}. Prijzen van {DATUM}."
        ch, cld = crumbs(("Vegan", "/vegan/"), (naam_, None))
        head = (ch + f'<h1>{ic} {esc(naam_)}: waar is het goedkoopst?</h1><p class="lead">{nlg(len(arr))} vegan producten bij {n_w} supermarkten. Nu het goedkoopst: <b>{esc(w[1])}</b> bij <b>{esc(nm(w[0]))}</b>.</p>'
                + '<ul class="chips">' + "".join(f'<li><a href="/vegan/{s2}/"{" aria-current=\"page\"" if s2 == sl else ""}>{i2} {esc(n2)}</a></li>' for s2, n2, i2 in VG_LIJST) + '</ul>')
        faq = [(f"Waar koop je {naam_.lower()} het goedkoopst?", f"Op {DATUM} is {w[1]} bij {nm(w[0])} het voordeligst: {eur(eff(w))}" + (f" ({_ut(w)})" if _ut(w) else "") + "."),
               (f"Welke supermarkten verkopen {naam_.lower()}?", ", ".join(nm(si) for si in sorted(best, key=lambda si: _gv_sort(best[si]))) + "."),
               ("Hoe weten jullie dat het vegan is?", "We tonen producten met vegan of 100% plantaardig in de naam, plantaardige zuivel- en vleesvervangers, tofu, tempeh en seitan, en merken die alleen plantaardig maken (zoals Alpro, Oatly en Violife). Controleer bij twijfel altijd het etiket.")]
        body = (f'<h2>Goedkoopst per supermarkt</h2><div class="tblwrap"><table class="ptable"><tbody>' + "".join(_vrij(p, naam_) for p in bestl) + "</tbody></table></div>"
                + (f'<h2>Alle {len(arr)} producten</h2><div class="tblwrap"><table class="ptable"><tbody>' + "".join(_vrij(p, naam_) for p in arr[:100]) + "</tbody></table></div>" if len(arr) > len(bestl) else "")
                + f'<p class="note">Bijgewerkt op {DATUM}. Prijzen van de webshops; lopende aanbiedingen tellen mee.</p>'
                + '<h2>Meer vegan</h2><ul class="links">' + "".join(f'<li><a href="/vegan/{s2}/">{i2} {esc(n2)}</a></li>' for s2, n2, i2 in VG_LIJST if s2 != sl) + _vg_maal + '</ul>' + faq_html(faq))
        schrijf(path, page(path, title, desc, head, body, [cld, faq_ld(faq)], og_title=f"{naam_}: goedkoopst bij {nm(w[0])}"))
        made.append((path, "0.7"))
    blok = ""
    for sl, naam_, ic in VG_LIJST:
        arr = sorted(VG_PER[sl], key=_gv_sort); w = arr[0]
        blok += f'<li><a href="/vegan/{sl}/"><b>{ic} {esc(naam_)}</b></a> <span class="sub">{nlg(len(arr))} producten bij {len({p[0] for p in arr})} supermarkten · voordeligst: {esc(w[1])} bij {esc(nm(w[0]))}, {eur(eff(w))}</span></li>'
    perwinkel = {}
    for sl, _, _ in VG_LIJST:
        for p in VG_PER[sl]: perwinkel[p[0]] = perwinkel.get(p[0], 0) + 1
    ww = sorted(perwinkel.items(), key=lambda kv: -kv[1])
    ch, cld = crumbs(("Vegan", None))
    head = ch + f'<h1>🌱 Vegan boodschappen: waar is het goedkoopst?</h1><p class="lead">{nlg(_vg_n)} vegan producten bij {len(ww)} supermarkten. Per soort zie je waar het het goedkoopst is.</p>'
    faq = [("Welke supermarkt heeft de meeste vegan producten?", f"Online vinden we nu de meeste vegan producten bij {nm(ww[0][0])} ({ww[0][1]}), gevolgd door {nm(ww[1][0])} ({ww[1][1]})." if len(ww) > 1 else ""),
           ("Wat is het verschil tussen vegan en vegetarisch?", "Vegetarisch is zonder vlees en vis. Vegan is helemaal plantaardig: ook zonder melk, kaas, eieren en honing. Niet alle vegetarische vleesvervangers zijn vegan; sommige bevatten ei of melk."),
           ("Is vegan ook lactosevrij?", "Ja, vegan producten bevatten geen melk en dus geen lactose. Daarom staan ze ook op de pagina lactosevrij."),
           *([("Wat is Veganuary?", "Veganuary is een jaarlijkse campagne waarbij mensen in januari een maand plantaardig eten. Op deze pagina zie je per soort waar vegan boodschappen het goedkoopst zijn; met het vegan weekmenu heb je meteen 5 avondmaaltijden met boodschappenlijst.")] if VANDAAG[5:7] == "01" else []),
           ("Hoe weten jullie dat het vegan is?", "We kijken naar de productnaam (vegan, 100% plantaardig, plantaardige drink of kaas, tofu, tempeh, seitan) en naar merken die alleen plantaardig maken. Controleer bij twijfel altijd het etiket.")]
    body = (('<p class="tiplink">🌱 Doe je in januari mee met <b>Veganuary</b>? Begin met het <a href="/maaltijden/weekmenu-vegan/">vegan weekmenu met boodschappenlijst</a> en kies hieronder per soort de goedkoopste supermarkt.</p>' if VANDAAG[5:7] == "01" else "")
            + f'<ul class="links">{blok}</ul>'
            + '<h2>Vegan koken</h2><p><a href="/maaltijden/weekmenu-vegan/">📅 Vegan weekmenu</a>: 5 plantaardige avondmaaltijden, samen ingekocht, met boodschappenlijst.</p><p><a href="/maaltijden/vegan/">🍽️ Vegan maaltijden met prijs per supermarkt</a>: complete avondmaaltijden zonder vlees, vis, zuivel en ei, met de goedkoopste winkel voor alle ingrediënten. In de app kun je bij elke categorie ook op <b>🌱 Alleen vegan</b> tikken.</p>'
            + f'<p class="note">Bijgewerkt op {DATUM}.</p>' + faq_html(faq) + '<p><a href="/lactosevrij/">Lactosevrij</a> · <a href="/glutenvrij/">Glutenvrij</a> · <a href="/eiwitrijk/">Eiwitrijk</a></p>')
    schrijf("/vegan/", page("/vegan/", f"Vegan boodschappen: {nlg(_vg_n)} producten vergeleken bij {len(ww)} supermarkten", f"Plantaardige melk, vegan kaas, vleesvervangers, tofu en meer: {nlg(_vg_n)} vegan producten bij {len(ww)} supermarkten naast elkaar op prijs per kilo of liter. Prijzen van {DATUM}.", head, body, [cld, faq_ld(faq)], og_title="Vegan boodschappen: waar is het goedkoopst?"))
    made.append(("/vegan/", "0.8"))
    print("/vegan/:", _vg_n, "producten in", len(VG_LIJST), "soorten:", {sl: len(VG_PER[sl]) for sl, _, _ in VG_LIJST})

# ---------- Halal en koosjer: producten, maaltijden en feestdagen ----------
HL_SOORTEN = [("vlees", "Halal kip en vlees", "🍗", ["kip", "vlees", "gehakt", "kalkoen", "merguez", "burger", "rund", "shoarma", "kebab", "tenders", "filet", "drumstick", "worst", "lams", "schnitzel", "nugget", "gyros"]),
              ("beleg", "Halal vleeswaren en spreads", "🥪", ["spread", "beleg", "plakjes", "rookvlees", "salami", "vleeswaren", "ham", "pastrami", "cervelaat"]),
              ("overig", "Overige halal producten", "🛒", [])]
HL_PER = {}
for p in prods:
    if not stores[p[0]].get("count") or not HALAL_RE.search(p[1]): continue
    n = p[1].lower(); sl = next((sl for sl, _, _, ws in HL_SOORTEN if ws and any(w in n for w in ws)), "overig")
    HL_PER.setdefault(sl, []).append(p)
_hl_n = sum(len(v) for v in HL_PER.values())
if _hl_n >= 5:
    _hl_lijst = [(sl, nm_, ic) for sl, nm_, ic, _ in HL_SOORTEN if HL_PER.get(sl)]
    # Per soort een eigen pagina, net als bij de gewone categorieën, vegan en glutenvrij.
    for sl, naam_, ic in _hl_lijst:
        arr = sorted(HL_PER[sl], key=_gv_sort)
        best = {}
        for p in arr: best.setdefault(p[0], p)
        bestl = sorted(best.values(), key=_gv_sort); w = bestl[0]
        path = f"/halal/{sl}/"
        ch, cld = crumbs(("Halal", "/halal/"), (naam_, None))
        head = (ch + f'<h1>{ic} {esc(naam_)}: waar is het goedkoopst?</h1><p class="lead">{nlg(len(arr))} halal producten bij {len(best)} supermarkten. Nu het goedkoopst: <b>{esc(w[1])}</b> bij <b>{esc(nm(w[0]))}</b>.</p>'
                + '<ul class="chips">' + "".join(f'<li><a href="/halal/{s2}/"{" aria-current=\"page\"" if s2 == sl else ""}>{i2} {esc(n2)}</a></li>' for s2, n2, i2 in _hl_lijst) + '</ul>')
        faq = [(f"Waar koop je {naam_.lower()} het goedkoopst?", f"Op {DATUM} is {w[1]} bij {nm(w[0])} het voordeligst: {eur(eff(w))}" + (f" ({_ut(w)})" if _ut(w) else "") + "."),
               ("Hoe weten jullie dat het halal is?", "We tonen producten met halal in de productnaam. Kijk voor zekerheid naar het halal-keurmerk op de verpakking.")]
        body = (f'<div class="tblwrap"><table class="ptable"><tbody>' + "".join(_vrij(p, naam_) for p in arr) + "</tbody></table></div>"
                + f'<p class="note">Bijgewerkt op {DATUM}. Controleer altijd het keurmerk op de verpakking.</p>'
                + '<h2>Meer halal</h2><ul class="links">' + "".join(f'<li><a href="/halal/{s2}/">{i2} {esc(n2)}</a></li>' for s2, n2, i2 in _hl_lijst if s2 != sl)
                + '<li><a href="/maaltijden/halal/">Halal maaltijden met prijs per supermarkt</a></li><li><a href="/maaltijden/weekmenu-halal/">📅 Halal weekmenu</a></li></ul>' + faq_html(faq))
        schrijf(path, page(path, f"{naam_} vergelijken: goedkoopst bij {nm(w[0])} ({MAAND})", f"{nlg(len(arr))} producten: {naam_.lower()} bij {len(best)} supermarkten naast elkaar, op prijs per kilo. Nu het voordeligst: {w[1]} bij {nm(w[0])} voor {eur(eff(w))}.", head, body, [cld, faq_ld(faq)]))
        made.append((path, "0.6"))
    blok = '<ul class="links">' + "".join(f'<li><a href="/halal/{sl}/"><b>{ic} {esc(naam_)}</b></a> <span class="sub">{len(HL_PER[sl])} producten bij {len({p[0] for p in HL_PER[sl]})} supermarkten · voordeligst: {esc(min(HL_PER[sl], key=_gv_sort)[1])} bij {esc(nm(min(HL_PER[sl], key=_gv_sort)[0]))}, {eur(eff(min(HL_PER[sl], key=_gv_sort)))}</span></li>' for sl, naam_, ic in _hl_lijst) + '</ul>'
    _hlw = sorted({p[0] for v in HL_PER.values() for p in v})
    ch, cld = crumbs(("Halal", None))
    faq = [("Welke supermarkten verkopen halal vlees?", ", ".join(nm(si) for si in _hlw) + ". Het meeste halal vlees is van het merk Wahid of het eigen halal-assortiment van de supermarkt."),
           ("Hoe weten jullie dat het halal is?", "We tonen producten met halal in de productnaam. Kijk voor zekerheid naar het halal-keurmerk op de verpakking."),
           ("Is vegetarisch eten altijd halal?", "Producten zonder vlees zijn meestal geschikt, maar let op gelatine (in snoep en toetjes), alcohol (in sommige sauzen en desserts) en E-nummers van dierlijke oorsprong. Vegan producten bevatten geen gelatine.")]
    head = ch + f'<h1>Halal boodschappen: waar is het goedkoopst?</h1><p class="lead">{nlg(_hl_n)} halal producten bij {len(_hlw)} supermarkten. Ook halal maaltijden en een halal weekmenu.</p>'
    body = (blok + '<h2>Halal koken</h2><ul class="links"><li><a href="/maaltijden/halal/">Halal maaltijden met prijs per supermarkt</a>: zonder varkensvlees en alcohol</li><li><a href="/maaltijden/weekmenu-halal/">📅 Halal weekmenu met boodschappenlijst</a></li><li><a href="/ramadan/">🌙 Ramadan en Suikerfeest: iftar-boodschappen vergelijken</a></li><li><a href="/vegan/">🌱 Vegan producten</a> (zonder vlees en gelatine)</li></ul>'
            + f'<p class="note">Producten met halal in de naam, bijgewerkt op {DATUM}. Controleer altijd het keurmerk op de verpakking.</p>' + faq_html(faq))
    schrijf("/halal/", page("/halal/", f"Halal boodschappen vergelijken: {nlg(_hl_n)} producten bij {len(_hlw)} supermarkten", f"Halal kip, gehakt, vleeswaren en meer bij {len(_hlw)} supermarkten naast elkaar op prijs per kilo. Met halal maaltijden en een halal weekmenu. Prijzen van {DATUM}.", head, body, [cld, faq_ld(faq)]))
    made.append(("/halal/", "0.7"))
    print("/halal/:", _hl_n, "producten")
# Koosjer: supermarkten zetten het hechsjer zelden online; daarom eerlijke uitleg, matzes en koosjere maaltijden.
_mz = sorted([p for p in prods if stores[p[0]].get("count") and re.search(r"\bmatze|matzes", p[1], re.I)], key=_gv_sort)
ch, cld = crumbs(("Koosjer", None))
faq = [("Kun je koosjer kopen in de supermarkt?", "Ja, maar supermarkten zetten het hechsjer (koosjer-keurmerk) bijna nooit in hun webshop. Veel gewone producten hebben wel een hechsjer op de verpakking; de lijsten daarvan worden bijgehouden door het Nederlands-Israëlitisch Kerkgenootschap (NIK). Koosjer vlees koop je bij een koosjere slager."),
       ("Wat betekent koosjer koken?", "Geen varkensvlees, schaaldieren of andere niet-koosjere dieren, vlees en zuivel niet samen in één maaltijd, en vlees dat koosjer geslacht is. Vis met schubben en vinnen, groente, fruit, eieren en granen zijn neutraal (parve)."),
       ("Hoe zijn de koosjere maaltijden gekozen?", "Het zijn recepten zonder varkensvlees, zonder schaaldieren en zonder vlees samen met zuivel. Kies voor vlees en bewerkte producten een variant met hechsjer.")]
head = ch + '<h1>Koosjer boodschappen en maaltijden</h1><p class="lead">Koosjer koken met supermarktboodschappen. Maaltijden zonder varkensvlees en zonder vlees met zuivel. Plus matzes voor Pesach.</p>'
body = ('<div class="panel"><p style="margin:0">Eerlijk is eerlijk: supermarkten zetten het koosjer-keurmerk (hechsjer) bijna nooit online. Wij kunnen dus geen product als koosjer markeren. Wel tonen we maaltijden die bij de koosjere regels passen, en producten die je voor de Joodse feestdagen nodig hebt.</p></div>'
        + '<h2>Koosjer koken</h2><ul class="links"><li><a href="/maaltijden/koosjer/">Koosjere maaltijden met prijs per supermarkt</a></li><li><a href="/maaltijden/weekmenu-koosjer/">📅 Koosjer weekmenu met boodschappenlijst</a></li><li><a href="/chanoeka/">🕎 Chanoeka</a> · <a href="/pesach/">Pesach</a></li></ul>'
        + (f'<h2>Matzes per supermarkt</h2><div class="tblwrap"><table class="ptable"><tbody>' + "".join(f'<tr><td><span class="shop">{esc(nm(p[0]))}</span> <a href="{esc(plink(p))}" rel="nofollow noopener" target="_blank" data-out="{stores[p[0]]["id"]}"><b>{esc(p[1])}</b></a><span class="sub">{esc(p[4] or "")}</span>{addbtn(p, "matzes")}</td><td class="p">{tag(eff(p))}<span class="sub">{esc(_ut(p))}</span></td></tr>' for p in _mz[:20]) + '</tbody></table></div><p class="note">Voor Pesach heb je matzes nodig die koosjer voor Pesach zijn; kijk op de verpakking.</p>' if _mz else "")
        + faq_html(faq))
schrijf("/koosjer/", page("/koosjer/", "Koosjer boodschappen: maaltijden, matzes en prijs per supermarkt", f"Koosjer koken met supermarktboodschappen: maaltijden zonder varkensvlees en zonder vlees met zuivel, matzes voor Pesach en de prijzen bij {AANTAL} supermarkten.", head, body, [cld, faq_ld(faq)]))
made.append(("/koosjer/", "0.6"))

# ---------- Aanbiedingen per product: "krat bier aanbieding", "gehakt aanbieding" ----------
AANB_PRODUCT = [  # (slug, naam, zoekpatroon in de actienaam, uitsluiten, vaste soorten om te vergelijken)
    ("krat-bier", "Krat bier", r"\bkrat\b|24 ?x ?30 ?cl|24 flesjes", r"alcoholvrij|0[.,]0|radler", ["pils krat 24 flesjes", "pils blikjes 33 cl tray 24", "pils blikken 50 cl tray 24"]),
    ("pils", "Bier", r"\bpils|\bbier\b|heineken|grolsch|hertog jan|amstel|bavaria|jupiler|brand\b", r"alcoholvrij|0[.,]0|radler|krat|glas|kaas", ["pils flesjes 6 pack", "pils blikjes 33 cl tray 24", "pils krat 24 flesjes"]),
    ("gehakt", "Gehakt", r"gehakt", r"vega|plantaardig|balletjes|gehaktbal|roasted|rode biet|kruim|soep|saus|pizza|lasagne|ovenschotel|burger|slavink|frikandel|kroket|nasi|bami|maaltijd", ["gehakt", "rundergehakt", "kipgehakt"]),
    ("kipfilet", "Kipfilet", r"kipfilet|kipdij", r"vega|beleg|plakjes|gerookt|salade|soep|wrap|kat|hond|krokant|schnitzel|burger|nugget|cordon|gepaneerd|spies|saté|sate", ["kipfilet", "kipdijfilet", "kipfiletblokjes"]),
    ("koffie", "Koffie", r"koffie|douwe egberts|nespresso|senseo|dolce gusto|lavazza|jacobs|cups|pads|bonen", r"koffiemelk|koffiecreamer|ijskoffie|koek|chocolade|zetapparaat|machine|filters?\b|ontkalker", ["koffiebonen", "filterkoffie", "koffiepads", "koffiecups"]),
    ("wasmiddel", "Wasmiddel", r"wasmiddel|waspoeder|wascapsules|caps\b|pods|ariel|persil|omo|robijn|dreft", r"afwas|vaatwas|hand|wasverzachter|wasparfum|parfum|droogtrommel|doekjes|vlekverwijderaar|spray|reiniger|toilet|kalk", ["wasmiddel vloeibaar", "waspoeder", "wascapsules", "wasmiddel"]),
    ("luiers", "Luiers", r"luier|pampers|huggies|billendoekjes", r"zalf|crème|creme|tas|wasverzachter", ["luiers", "billendoekjes"]),
    ("cola", "Cola en frisdrank", r"\bcola\b|coca|pepsi|fanta|sprite|7up|frisdrank|\bsinas\b|fernandes|ice tea|lipton", r"cola ?kaas|snoep|drop|zuurtjes|gum|chips|cookie|bakery|water|kies & mix|kies en mix|vla\b|ijs\b|yoghurt|dubbelfris|chocolade", ["coca-cola", "cola", "fanta", "sinas", "ice tea"]),
    ("toiletpapier", "Toiletpapier", r"toiletpapier|wc-?papier|keukenpapier|edet|page\b|lotus", r"reiniger|blok|eend|houder", ["toiletpapier", "keukenpapier"]),
    ("kaas", "Kaas", r"\bkaas\b|belegen|jong belegen|gouda|leerdammer|old amsterdam|beemster|milner|parrano", r"kaasstengels|kaasbroodje|chips|saus|stengels|croissant|soep|pizza|salade|snack|soufflé|souffle|kroket|tosti", ["jong belegen kaas", "belegen kaas", "oude kaas", "geraspte kaas"]),
    ("eieren", "Eieren", r"\beieren\b|scharrelei|vrije uitloop", r"chocolade|paas|salade|gekookt|gevuld|noedel|spread", ["eieren", "scharreleieren"]),
    ("chips", "Chips", r"chips|lay'?s|pringles|doritos|croky|smiths|hamka", r"stokbrood|chocolade", ["chips naturel", "chips paprika", "chips"]),
    ("wijn", "Wijn", r"\bwijn\b|rode wijn|witte wijn|rosé|merlot|chardonnay|sauvignon|cabernet|prosecco|cava", r"azijn|saus|glas|kurk", ["rode wijn", "witte wijn", "rosé"]),
    ("boter", "Boter en margarine", r"roomboter|boter\b|margarine|blue band|becel|halvarine|bak en braad", r"pinda|koek|cake|croissant|ham|sprits|speculaas|taart|brood", ["roomboter", "margarine", "halvarine"]),
    ("coca-cola", "Coca-Cola", r"coca-?cola", r"chips|snoep|gum", ["coca-cola", "coca-cola zero"], True),
    ("pepsi-max", "Pepsi Max", r"pepsi", r"chips|snoep", ["pepsi max"], True),
    ("red-bull", "Red Bull", r"red ?bull", r"", ["red bull"], True),
    ("ben-jerrys", "Ben & Jerry's", r"ben ?(&|en|and) ?jerry", r"", [], True),
    ("ijs", "IJs", r"\bijs\b|magnum|cornetto|ben ?(&|en) ?jerry|haagen|häagen|carte d'or|\bola\b", r"ijsberg|ijsthee|ice ?tea|ijsklont|ijskoffie|ijsblok|ijzer", ["roomijs", "ijs"], True),
    ("hertog-jan", "Hertog Jan", r"hertog jan", r"alcoholvrij|0[.,]0", [], True),
    ("heineken", "Heineken", r"heineken", r"alcoholvrij|0[.,]0", [], True),
    ("dolce-gusto", "Dolce Gusto", r"dolce gusto", r"machine|apparaat", [], True),
    ("koffiecups", "Koffiecups (Nespresso)", r"nespresso|koffiecups|capsules|l'or espresso", r"machine|apparaat|dolce gusto", ["koffiecups"], True),
    ("douwe-egberts", "Douwe Egberts", r"douwe egberts", r"machine|apparaat", [], True),
    ("mosselen", "Mosselen", r"mossel", r"saus|kruiden", ["mosselen"], True),
    ("pizza", "Pizza", r"pizza", r"saus|kruiden|deeg|bodem|snijder|steen|chips|tomaten", ["pizza"], True),
    ("pampers", "Pampers", r"pampers", r"", ["luiers"], True),
    ("ariel", "Ariel", r"\bariel\b", r"", ["wasmiddel"], True),
    ("lays", "Lay's chips", r"lay'?s\b", r"", ["chips naturel"], True),
]
def _o_unit(o):
    return o.get("pp") if o.get("pp") else None
_wk = datetime.date.fromisoformat(VANDAAG).isocalendar()[1]
AP_LIJST = []
for sl, naam_, pat, uit, termen, *merk in AANB_PRODUCT:
    rx, rxu = re.compile(pat, re.I), re.compile(uit, re.I)
    acts = [o for o in OFFERS if rx.search(o["n"]) and not rxu.search(o["n"])]
    ts = [t for t in termen if t in PICKED]
    if len(acts) < 3 and not ts and not merk: continue
    nu_ = [o for o in acts if not o.get("v") or o["v"] <= VANDAAG]; straks = [o for o in acts if o.get("v") and o["v"] > VANDAAG]
    met_eh = [o for o in nu_ if _o_unit(o)]
    nu_.sort(key=lambda o: (_o_unit(o) if _o_unit(o) else 1e9, o["p"]))
    winkels_ = sorted({o["s"] for o in nu_}, key=lambda w: NAMEN.get(w, w))
    path = f"/aanbieding/{sl}/"
    goed = nu_[0] if nu_ else None
    title = f"{naam_} aanbieding week {_wk}: " + (f"{nlg(len(nu_))} acties, goedkoopst bij {NAMEN.get(goed['s'], goed['s'])}" if goed else "prijzen per supermarkt")
    # Max. 60 tekens: dan "AH" i.p.v. "Albert Heijn" (zo zoeken mensen ook: "chips aanbieding ah").
    if len(title) > 60 and goed and goed["s"] == "ah": title = title.replace("goedkoopst bij Albert Heijn", "goedkoopst bij AH")
    if not nu_:
        desc = (f"Is {naam_} deze week in de aanbieding? Nu is er geen {naam_.lower()}-actie" + (f"; vanaf {kortdag(straks[0]['v'])} wel bij {NAMEN.get(straks[0]['s'], straks[0]['s'])}" if straks else "")
                + f". Bekijk de gewone prijzen per supermarkt en zie meteen wanneer er een nieuwe aanbieding is. Prijzen van {DATUM}.")
    else: desc = (f"Alle {nlg(len(nu_))} {naam_.lower()}-aanbiedingen van {', '.join(NAMEN.get(w, w) for w in winkels_)} naast elkaar" + (f", op prijs per {'liter' if goed and goed.get('eh') == 'l' else 'kilo'}" if met_eh else "")
            + (f". Nu het voordeligst: {goed['n'][:60]} voor {eur(goed['p'])}" if goed else "") + f". Prijzen van {DATUM}.")
    ch, cld = crumbs(("Aanbiedingen", "/aanbiedingen/"), (f"{naam_} aanbieding", None))
    head = ch + (f'<h1>{esc(naam_)} aanbieding deze week</h1><p class="lead">Week {_wk}: <b>{nlg(len(nu_))}</b> acties bij {len(winkels_)} supermarkten'
                 + (f", de voordeligste per {'liter' if goed and goed.get('eh') == 'l' else 'kilo'} eerst" if met_eh else ", de goedkoopste eerst") + f". Prijzen van {DATUM} met de nieuwe acties.</p>" + deel_html(f"{naam_} in de aanbieding deze week: alle supermarkten naast elkaar", path))
    faq = []
    if goed: faq.append((f"Waar is {naam_.lower()} deze week in de aanbieding?", f"In week {_wk} hebben {', '.join(NAMEN.get(w, w) for w in winkels_)} {naam_.lower()} in de aanbieding. Het voordeligst is nu {goed['n']} bij {NAMEN.get(goed['s'], goed['s'])} voor {eur(goed['p'])}" + (f" ({goed['lbl']})" if goed.get('lbl') else "") + "."))
    if ts:
        top_, n_ = winnaar(ts)
        faq.append((f"Waar is {naam_.lower()} zonder aanbieding het goedkoopst?", f"Zonder actie is {nm(top_)} bij {n_} van de {len(ts)} vergeleken soorten het goedkoopst. Zie de tabel op deze pagina."))
    faq.append(("Hoe vaak wordt dit bijgewerkt?", "Elke ochtend, met de acties van de webshops en folders van de supermarkten. De meeste weekacties lopen van maandag of woensdag tot en met zondag of dinsdag."))
    body = ((f'<h2>Aanbiedingen deze week</h2><ul class="offers" id="grid">' + "".join(offer_card(o) for o in nu_[:60]) + "</ul>" if nu_ else '<p class="note">Op dit moment zijn er geen acties. Hieronder de vaste prijzen.</p>')
            + (f'<h2>Binnenkort in de aanbieding</h2><ul class="offers">' + "".join(offer_card(o) for o in straks[:20]) + "</ul>" if straks else "")
            + (f'<h2>Vaste prijzen: waar is {esc(naam_.lower())} altijd het goedkoopst?</h2>{cat_tabel(ts)}' if ts else "")
            + '<h2>Meer aanbiedingen per product en merk</h2><ul class="links">' + "".join(f'<li><a href="/aanbieding/{s2}/">{esc(n2)} aanbieding</a></li>' for s2, n2, *_ in AANB_PRODUCT if s2 != sl)
            + '<li><a href="/aanbiedingen/">Alle aanbiedingen van deze week</a></li></ul>' + faq_html(faq))
    _aph = page(path, title, desc, head, body, [cld, faq_ld(faq)], actief="/aanbiedingen/", og_title=f"{naam_} aanbieding week {_wk}")
    # Een week zonder (of met bijna geen) acties: pagina blijft bestaan, maar tijdelijk niet in Google (lege pagina's tellen als dun).
    if len(nu_) < 3: _aph = _aph.replace('<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex,follow">', 1)
    else: made.append((path, "0.8"))
    schrijf(path, _aph); AP_LIJST.append((sl, naam_, len(nu_)))
print(len(AP_LIJST), "aanbieding-per-productpagina's:", ", ".join(f"{a} ({c})" for a, _, c in AP_LIJST))

# ---------- Besparen op boodschappen: tips onderbouwd met de prijzen van vandaag ----------
_AM = (set(AMERK) | {"calvé", "calve", "jif", "skippy", "venz", "de ruijter", "douwe", "lavazza", "coca-cola", "coca", "pepsi", "fanta", "hellmann's", "hellmanns", "heinz", "remia",
       "zaanse", "campina", "arla", "melkunie", "lurpak", "président", "lay's", "lays", "croky", "pringles", "ariel", "omo", "robijn", "dreft", "persil", "unox", "honig", "knorr",
       "conimex", "barilla", "hero", "optimel", "danone", "becel", "blue", "lipton", "pickwick", "page", "edet", "verkade", "lu", "mutti", "bertolli", "grand'italia", "lassie", "jacobs", "senseo", "nescafé", "nescafe"}) - HUISMERK_W
def _unit(p):
    v = vgl_unit(p); return v if v else None
_huis_vb = []
HUIS_LBL = {"Cola (alle merken) fles 1,5 liter": "Cola (fles 1,5 liter)", "Cola (alle merken) blikjes 33 cl 8- tot 12-pack": "Cola (blikjes, multipack)"}
for t in ["pindakaas", "hagelslag", "koffiebonen", "filterkoffie", "chips naturel", "toiletpapier", "mayonaise", "ketchup", "jam", "appelsap", "spaghetti", "macaroni",
          "tomatenpuree", "halfvolle melk", "vla", "cornflakes", "appelmoes", "wasmiddel vloeibaar", "keukenpapier", "frituursaus", "Cola (alle merken) fles 1,5 liter", "Cola (alle merken) blikjes 33 cl 8- tot 12-pack"]:
    if t not in PICKED: continue
    _cola = t.startswith("Cola")
    goed = [p for p in matches(t) if (_cola or id(p) not in BAD) and _unit(p) and not re.search(r"loempia|rozenbottel|met |minder zoet|light|zero|no sugar|halfvol|0%|bio|lactosevrij|zoetzuur|dille|nacho|cherry|vanill|lemon|lime|cafe", p[1].lower())]
    if len(goed) >= 4:
        _md = statistics.median(_unit(p) for p in goed); goed = [p for p in goed if _md / 3 <= _unit(p) <= _md * 3]
    huis = [p for p in goed if eerste_woord(p[1]) in HUISMERK_W]
    am = [p for p in goed if eerste_woord(p[1]) in _AM]
    if _cola: am = [p for p in goed if eerste_woord(p[1]) in ("coca", "coca-cola")]
    if not huis or not am: continue
    h, a_ = min(huis, key=_unit), min(am, key=_unit)
    if _unit(a_) <= 0: continue
    pct = 1 - _unit(h) / _unit(a_)
    if 0.05 <= pct <= 0.85 and h[6] == a_[6]: _huis_vb.append((t, h, a_, pct))
_huis_vb = sorted({v[0]: v for v in _huis_vb}.values(), key=lambda v: -v[3])
for _v in _huis_vb:
    if "Cola" in _v[0]: print("cola huismerk:", _v[0], _v[1][1], _v[1][0], _v[2][1], _v[2][0], round(_v[3]*100))
if PAK and _huis_vb:
    w, l = PAK[0], PAK[-1]
    med = statistics.median(v[3] for v in _huis_vb)
    acts_nu = [o for o in NU_GELDIG if o.get("pct")]
    gem_k = statistics.mean(o["pct"] for o in acts_nu) if acts_nu else 0
    wm = WEEKMENU_PRIJS.get("weekmenu")
    tips = [
        ("Kies de goedkoopste supermarkt", f"Een vast mandje van {len(PAKTERMEN)} basisboodschappen kost nu {eur(w['tot'])} bij {nm(w['si'])} en {eur(l['tot'])} bij {nm(l['si'])}: {eur(l['tot'] - w['tot'])} verschil voor precies dezelfde boodschappen. Doe je elke week zo'n mandje, dan scheelt dat ruim {eur((l['tot'] - w['tot']) * 52)} per jaar.", "/goedkoopste-supermarkt/", "Bekijk de ranglijst"),
        ("Neem het huismerk", f"Bij {len(_huis_vb)} gewone boodschappen vergeleken we het goedkoopste huismerk met het goedkoopste A-merk, per kilo of liter. Het huismerk is gemiddeld {round(med * 100)}% goedkoper. De grootste verschillen staan in de tabel hieronder.", None, None),
        ("Vergelijk op prijs per kilo of liter", "Een grotere verpakking is vaak goedkoper per kilo, maar niet altijd; en een actie met 'tweede halve prijs' is soms duurder dan het huismerk zonder actie. Kijk daarom naar de prijs per kilo of liter: die staat op deze site bij elk product.", "/vergelijk/", "Alle producten vergelijken"),
        ("Gebruik de aanbiedingen, maar slim", f"Deze week lopen er {len(acts_nu)} acties met gemiddeld {round(gem_k * 100)}% korting. Koop vooral dingen die je toch al nodig hebt en lang houdbaar zijn, zoals koffie, wasmiddel en toiletpapier.", "/aanbiedingen/", "Aanbiedingen van deze week"),
        ("Plan je maaltijden", (f"Met een weekmenu koop je alleen wat je nodig hebt en gooi je minder weg. Ons goedkope weekmenu: 5 avondmaaltijden voor 4 personen voor {eur(wm[0])} bij {nm(wm[1])}, dat is {eur(wm[0] / 20)} per persoon per maaltijd." if wm else "Met een weekmenu koop je alleen wat je nodig hebt en gooi je minder weg."), "/maaltijden/weekmenu/", "Bekijk het weekmenu"),
        ("Maak een boodschappenlijst", "Met een lijst koop je minder op impuls. Zet hem op deze site en je ziet meteen bij welke supermarkt je hele lijst het goedkoopst is, en of het loont om een deel ergens anders te halen.", "/", "Maak je lijst"),
        ("Zet een prijsalarm", "Koop je vaak hetzelfde, zoals koffiebonen of luiers? Zet een prijsalarm en krijg een mail als de prijs per kilo onder jouw grens komt.", "/", "Zoek een product"),
        ("Kook met goedkope basis", "Aardappelen, rijst, pasta, linzen en bonen zijn per portie veel goedkoper dan vlees. Een paar keer per week vegetarisch of met minder vlees scheelt snel een paar euro.", "/maaltijden/goedkoop-avondeten/", "De 10 goedkoopste maaltijden"),
    ]
    tiphtml = "".join(f'<h2>{i + 1}. {esc(t)}</h2><p>{esc(x)}</p>' + (f'<p><a href="{h}">{esc(lt)} →</a></p>' if h else "") + ("HUISTABEL" if i == 1 else "") for i, (t, x, h, lt) in enumerate(tips))
    tab = ('<div class="tblwrap"><table class="ptable"><thead><tr><th>Product</th><th>Huismerk</th><th>A-merk</th><th style="text-align:right">Scheelt</th></tr></thead><tbody>'
           + "".join(f'<tr><td><a href="/vergelijk/{slug(t)}/">{esc(HUIS_LBL.get(t, cap(t)))}</a></td><td>{esc(h[1])}<span class="sub">{esc(nm(h[0]))} · {eur(_unit(h))} per {"liter" if h[6] == "l" else "kilo" if h[6] == "kg" else "stuk"}</span></td><td>{esc(a_[1])}<span class="sub">{esc(nm(a_[0]))} · {eur(_unit(a_))}</span></td><td class="p"><b>{round(pct * 100)}%</b></td></tr>' for t, h, a_, pct in _huis_vb[:25])
           + "</tbody></table></div>")
    tiphtml = tiphtml.replace("HUISTABEL", tab)
    faq = [("Hoeveel bespaar je met huismerken?", f"Bij de producten die we vergeleken is het goedkoopste huismerk gemiddeld {round(med * 100)}% goedkoper dan het goedkoopste A-merk, per kilo of liter ({DATUM})."),
           ("Welke supermarkt is het goedkoopst?", f"Op {DATUM} is {nm(w['si'])} het goedkoopst voor een vast mandje basisboodschappen: {eur(w['tot'])}, tegen {eur(l['tot'])} bij {nm(l['si'])}."),
           ("Hoe bespaar je het meest op boodschappen?", "Kies een goedkope supermarkt, neem huismerken, vergelijk op prijs per kilo, plan je maaltijden en koop aanbiedingen alleen als je ze toch nodig hebt. Samen scheelt dat al snel tientallen euro's per maand.")]
    ch, cld = crumbs(("Besparen op boodschappen", None))
    title = f"Besparen op boodschappen: 8 tips met echte prijzen ({MAAND})"
    desc = f"Hoe bespaar je op boodschappen? Huismerken zijn nu gemiddeld {round(med * 100)}% goedkoper en {nm(w['si'])} scheelt {eur(l['tot'] - w['tot'])} per mandje met {nm(l['si'])}. 8 tips, onderbouwd met de prijzen van vandaag."
    head = ch + f'<h1>Besparen op boodschappen: 8 tips met echte prijzen</h1><p class="lead">Wat het vandaag écht scheelt, met de prijzen van {AANTAL} supermarkten. Bijgewerkt op {DATUM}.</p>'
    body = tiphtml + '<h2>Meer weten</h2><ul class="links"><li><a href="/eten-voor-50-euro-per-week/">Eten voor 50 euro per week</a></li><li><a href="/studentenboodschappen/">Studentenboodschappen</a></li><li><a href="/prijsrapport/">Prijsrapport van deze maand</a></li><li><a href="/huismerk-of-a-merk/">Huismerk of A-merk: per product vergeleken</a></li><li><a href="/voor-hulpverleners/">Voor budgetcoaches en schuldhulpverlening</a></li><li><a href="/boodschappen-per-week/">Wat kosten boodschappen per week?</a></li><li><a href="/prijsindex/">Worden boodschappen duurder? De prijsindex</a></li></ul>' + faq_html(faq) + '<a class="cta" href="/">Bereken het voor je eigen lijst</a>'
    schrijf("/besparen/", page("/besparen/", title, desc, head, body, [cld, faq_ld(faq)], og_title="Besparen op boodschappen: 8 tips met echte prijzen"))
    made.append(("/besparen/", "0.9"))
    print("/besparen/:", len(_huis_vb), "huismerkvergelijkingen, mediaan", round(med * 100), "%")

# ---------- Huismerk of A-merk ----------
if _huis_vb:
    med = statistics.median(v[3] for v in _huis_vb)
    ch, cld = crumbs(("Besparen", "/besparen/"), ("Huismerk of A-merk", None))
    rij = "".join(f'<tr><td><a href="/vergelijk/{slug(t)}/"><b>{esc(cap(t))}</b></a><span class="sub">Huismerk: {esc(h[1])} ({esc(nm(h[0]))}), {eur(_unit(h))} per {"liter" if h[6] == "l" else "kilo" if h[6] == "kg" else "stuk"}</span><span class="sub">A-merk: {esc(a_[1])} ({esc(nm(a_[0]))}), {eur(_unit(a_))}</span></td><td class="p"><b>{round(pct * 100)}%</b><span class="sub">goedkoper</span></td></tr>' for t, h, a_, pct in _huis_vb)
    faq = [("Is een huismerk goedkoper dan een A-merk?", f"Ja, bijna altijd. Bij de {len(_huis_vb)} producten die we vandaag vergeleken is het goedkoopste huismerk gemiddeld {round(med * 100)}% goedkoper dan het goedkoopste A-merk, per kilo of liter."),
           ("Is een huismerk slechter?", "Niet per se. Huismerken worden vaak in dezelfde fabrieken gemaakt, en de Consumentenbond vindt huismerken in tests regelmatig even goed of beter. Smaak en samenstelling verschillen per product; probeer het gewoon eens."),
           ("Wat zijn huismerken?", "Producten onder de naam van de supermarkt zelf, zoals AH, Jumbo, PLUS, 1 de Beste (Dirk), G'woon (Hoogvliet, DekaMarkt, SPAR) en de eigen merken van Lidl en Aldi.")]
    head = ch + f'<h1>Huismerk of A-merk: hoeveel scheelt het?</h1><p class="lead">Het goedkoopste huismerk is vandaag gemiddeld <b>{round(med * 100)}% goedkoper</b> dan het goedkoopste A-merk, per kilo of liter. Hieronder per product.</p>'
    body = (f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Product</th><th style="text-align:right">Scheelt</th></tr></thead><tbody>{rij}</tbody></table></div>'
            f'<p class="note">Vergeleken op {DATUM}: per product het goedkoopste huismerk en het goedkoopste A-merk bij alle supermarkten, op prijs per kilo, liter of stuk. Lopende aanbiedingen tellen mee.</p>'
            + faq_html(faq) + '<p><a href="/besparen/">Meer bespaartips →</a></p><a class="cta" href="/">Vergelijk je eigen lijst</a>')
    schrijf("/huismerk-of-a-merk/", page("/huismerk-of-a-merk/", f"Huismerk of A-merk: gemiddeld {round(med * 100)}% goedkoper ({MAAND})", f"Huismerk vs A-merk: bij {len(_huis_vb)} producten is het huismerk vandaag gemiddeld {round(med * 100)}% goedkoper per kilo of liter. Per product vergeleken, bijgewerkt op {DATUM}.", head, body, [cld, faq_ld(faq)]))
    made.append(("/huismerk-of-a-merk/", "0.8"))

# ---------- Wat kosten boodschappen per week? ----------
# Een duidelijk, zelf samengesteld weekpakket per persoon (ontbijt en lunch) plus 7 avondmaaltijden uit het goedkope weekmenu.
WEEK_PP = [("volkoren brood", 1.5, "st", "Volkorenbrood (1,5 brood)"), ("halfvolle melk", 2, "l", "Halfvolle melk (2 liter)"), ("yoghurt", 1, "l", "Yoghurt (1 liter)"),
           ("jonge kaas", .15, "kg", "Kaas (150 gram)"), ("pindakaas", .1, "kg", "Pindakaas (100 gram)"), ("roomboter", .1, "kg", "Boter (100 gram)"),
           ("eieren", 4, "st", "Eieren (4)"), ("appels", 1, "kg", "Appels (1 kilo)"), ("bananen", .7, "kg", "Bananen (700 gram)"), ("filterkoffie", .1, "kg", "Koffie (100 gram)")]
def _itemprijs(t, q, u, si):
    rows = PICKED.get(t, [])
    p = next((p for s_, p in rows if s_ == si), None)
    if not p: return None, None
    v = vgl_unit(p) if p[6] == u and vgl_unit(p) else None
    return (v * q if v else eff(p)), p
_wk_items = {si: [_itemprijs(t, q, u, si) for t, q, u, _ in WEEK_PP] for si, st_ in enumerate(stores) if st_.get("count")}
_wk_med = [statistics.median([v[i][0] for v in _wk_items.values() if v[i][0]] or [0]) for i in range(len(WEEK_PP))]
def _weekprijs(si):
    """Kosten van het weekpakket per persoon bij winkel si; ontbreken er hoogstens 2 producten, dan telt daarvoor de middenprijs."""
    it = _wk_items[si]; mist = sum(1 for k, p in it if k is None)
    if mist > 2: return None, []
    return sum(k if k is not None else _wk_med[i] for i, (k, p) in enumerate(it)), it
_wm = WEEKMENU_PRIJS.get("weekmenu")
_wk_rij = []
for si, st_ in enumerate(stores):
    if not st_.get("count"): continue
    t, r = _weekprijs(si)
    if t: _wk_rij.append((si, t, r))
_wk_rij.sort(key=lambda x: x[1])
print("weekpakket:", "weekmenu" if _wm else "geen weekmenu", len(_wk_rij), "winkels compleet")
if _wm and len(_wk_rij) >= 3:
    avond_pp = _wm[0] / 20 * 7  # 7 avondmaaltijden per persoon, uit het weekmenu (5 maaltijden voor 4 personen)
    lo, hi = _wk_rij[0], _wk_rij[-1]
    def bedrag(pers, si_t): return si_t * pers + avond_pp * pers
    rows = "".join(f'<tr><td><b>{n} {"persoon" if n == 1 else "personen"}</b></td><td class="p">{eur(bedrag(n, lo[1]))}<span class="sub">per week</span></td><td class="p">{eur(bedrag(n, lo[1]) * 52 / 12)}<span class="sub">per maand</span></td></tr>' for n in (1, 2, 3, 4))
    lijst = "".join(f"<li>{esc(lbl)}</li>" for _, _, lbl in [(0, 0, x[3]) for x in WEEK_PP])
    perw = "".join(f'<tr{" class=win" if i == 0 else ""}><td><b>{i + 1}. {esc(nm(si))}</b></td><td class="p">{eur(t)}</td></tr>' for i, (si, t, r) in enumerate(_wk_rij))
    ch, cld = crumbs(("Besparen", "/besparen/"), ("Boodschappen per week", None))
    faq = [("Hoeveel geef je uit aan boodschappen per week?", f"Kook je zuinig en doe je boodschappen bij de goedkoopste supermarkt, dan kom je met ons rekenvoorbeeld op ongeveer {eur(bedrag(1, lo[1]))} per persoon per week, en {eur(bedrag(4, lo[1]))} voor een gezin van 4 ({DATUM}). Met A-merken, vlees elke dag en snacks ligt het bedrag al snel een stuk hoger."),
           ("Hoeveel geld voor boodschappen per maand?", f"Volgens hetzelfde voorbeeld ongeveer {eur(bedrag(1, lo[1]) * 52 / 12)} per maand voor 1 persoon en {eur(bedrag(2, lo[1]) * 52 / 12)} voor 2 personen. Het Nibud geeft eigen richtbedragen per huishouden; dit is wat het met de echte prijzen van vandaag kost."),
           ("Hoe is dit berekend?", f"Per persoon per week: een vast pakket voor ontbijt en lunch (zie de lijst) bij de goedkoopste supermarkt, plus 7 avondmaaltijden van het goedkope weekmenu ({eur(_wm[0] / 20)} per persoon per maaltijd). Drinken, snacks, verzorging en schoonmaakmiddelen tellen niet mee.")]
    head = ch + f'<h1>Wat kosten boodschappen per week?</h1><p class="lead">Met de echte prijzen van vandaag: zuinig eten kost ongeveer <b>{eur(bedrag(1, lo[1]))} per persoon per week</b>, bij {esc(nm(lo[0]))}. Voor een gezin van 4 is dat {eur(bedrag(4, lo[1]))}.</p>'
    body = (f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Huishouden</th><th style="text-align:right">Week</th><th style="text-align:right">Maand</th></tr></thead><tbody>{rows}</tbody></table></div>'
            f'<h2>Wat zit erin?</h2><p>Per persoon per week, voor ontbijt en lunch:</p><ul class="links">{lijst}</ul><p>Plus 7 avondmaaltijden uit het <a href="/maaltijden/weekmenu/">goedkope weekmenu</a> ({eur(avond_pp)} per persoon per week).</p>'
            f'<h2>Ontbijt en lunch per supermarkt</h2><p class="note">Het weekpakket voor 1 persoon, zonder avondeten.</p><div class="tblwrap"><table class="ptable"><tbody>{perw}</tbody></table></div>'
            + faq_html(faq) + '<p><a href="/besparen/">Zo bespaar je nog meer →</a></p><a class="cta" href="/">Bereken het voor je eigen lijst</a>')
    schrijf("/boodschappen-per-week/", page("/boodschappen-per-week/", f"Wat kosten boodschappen per week? Vanaf {eur(bedrag(1, lo[1]))} per persoon ({MAAND})", f"Hoeveel geld kwijt aan boodschappen per week of maand? Met de echte prijzen van vandaag: ongeveer {eur(bedrag(1, lo[1]))} per persoon per week, {eur(bedrag(4, lo[1]))} voor 4 personen. Zo is het berekend.", head, body, [cld, faq_ld(faq)]))
    made.append(("/boodschappen-per-week/", "0.8"))
    print("/boodschappen-per-week/:", eur(bedrag(1, lo[1])), "pp")
    # Budgetpagina's: eten voor 50 euro per week en studentenboodschappen (zelfde rekenvoorbeeld, echte prijzen van vandaag)
    _wm_si = _wm[1]
    _tips = ('<h2>Zo blijf je binnen je budget</h2><ul><li><b>Begin bij je budget</b>: vul je weekbedrag in en krijg <a href="/weekbudget/">een weekmenu dat erbinnen past</a>, met boodschappenlijst.</li><li><b>Kook met een weekmenu</b> en koop alles in één keer: ingrediënten die in meer gerechten zitten koop je maar één keer. <a href="/maaltijden/weekmenu/">Bekijk het goedkope weekmenu met boodschappenlijst</a>.</li>'
             '<li><b>Kies huismerken</b>: die zijn vaak een derde goedkoper. <a href="/huismerk-of-a-merk/">Huismerk of A-merk per product</a>.</li>'
             '<li><b>Kook voor meer dagen</b> en vries porties in; dat scheelt geld en tijd.</li>'
             '<li><b>Let op de prijs per kilo</b>, niet op de prijs van het pak. En check of een aanbieding echt goedkoper is: daarvoor tonen we bij elk product of de prijs lager of hoger is dan normaal.</li>'
             '<li><b>Vergelijk je eigen lijst</b>: in de app zie je in één keer welke supermarkt voor jouw boodschappen het goedkoopst is.</li></ul>')
    b1, b2 = bedrag(1, lo[1]), bedrag(2, lo[1])
    past = "past" if b2 <= 50 else "past net niet"
    ch, cld = crumbs(("Besparen", "/besparen/"), ("Eten voor 50 euro per week", None))
    faq = [("Kun je met 2 personen eten voor 50 euro per week?", f"Ja, als je zuinig kookt: met de prijzen van {DATUM} kost ons rekenvoorbeeld voor 2 personen {eur(b2)} per week bij {nm(lo[0])}. Dat is ontbijt, lunch en 7 avondmaaltijden."),
           ("Hoeveel kost eten per persoon per week?", f"Ongeveer {eur(b1)} per persoon per week bij de goedkoopste supermarkt, met het goedkope weekmenu als avondeten."),
           ("Wat is het goedkoopste avondeten?", f"Bekijk de 10 goedkoopste maaltijden: die kosten soms minder dan 2 euro per persoon.")]
    head = ch + f'<h1>Eten voor 50 euro per week: zo doe je het</h1><p class="lead">Met de echte prijzen van vandaag kost zuinig eten voor <b>2 personen {eur(b2)} per week</b> bij {esc(nm(lo[0]))}: ontbijt, lunch en 7 avondmaaltijden. Dat {past} binnen 50 euro.</p>'
    body = (f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Huishouden</th><th style="text-align:right">Per week</th></tr></thead><tbody>'
            + "".join(f'<tr><td><b>{n} {"persoon" if n == 1 else "personen"}</b></td><td class="p">{eur(bedrag(n, lo[1]))}{" ✓ onder € 50" if bedrag(n, lo[1]) <= 50 else ""}</td></tr>' for n in (1, 2, 3, 4))
            + f'</tbody></table></div><p class="note">Ontbijt en lunch: een vast weekpakket (brood, melk, yoghurt, kaas, pindakaas, boter, eieren, fruit en koffie) bij {esc(nm(lo[0]))}. Avondeten: het <a href="/maaltijden/weekmenu/">goedkope weekmenu</a>, {eur(_wm[0] / 20)} per persoon per maaltijd. Prijzen van {DATUM}.</p>'
            + _tips + faq_html(faq) + '<p><a href="/boodschappen-per-week/">Wat kosten boodschappen per week?</a> · <a href="/maaltijden/goedkoop-avondeten/">De 10 goedkoopste maaltijden</a> · <a href="/studentenboodschappen/">Studentenboodschappen</a></p>')
    schrijf("/eten-voor-50-euro-per-week/", page("/eten-voor-50-euro-per-week/", f"Eten voor 50 euro per week (2 personen): kan dat? ({MAAND})", f"Boodschappen voor 50 euro per week: met de echte prijzen van vandaag kost zuinig eten voor 2 personen {eur(b2)} per week. Met weekmenu, boodschappenlijst en tips.", head, body, [cld, faq_ld(faq)]))
    made.append(("/eten-voor-50-euro-per-week/", "0.7"))
    ch, cld = crumbs(("Besparen", "/besparen/"), ("Studentenboodschappen", None))
    faq = [("Hoeveel geeft een student uit aan boodschappen?", f"Met ons rekenvoorbeeld kost zuinig eten voor 1 persoon {eur(b1)} per week, ongeveer {eur(b1 * 52 / 12)} per maand, bij {nm(lo[0])}."),
           ("Welke supermarkt is het goedkoopst voor studenten?", f"Voor dit weekpakket is {nm(lo[0])} nu het goedkoopst. Voor je eigen lijst kan het anders uitvallen; vergelijk die in de app."),
           ("Hoe kook je goedkoop voor 1 persoon?", "Kook voor 4 porties en vries de rest in, of eet het de volgende dag. Een weekmenu voor 4 personen is voor 1 persoon goed voor bijna 3 weken avondeten uit de vriezer.")]
    head = ch + f'<h1>Studentenboodschappen: goedkoop eten op kamers</h1><p class="lead">Zuinig eten kost met de prijzen van vandaag ongeveer <b>{eur(b1)} per week</b> ({eur(b1 * 52 / 12)} per maand) bij {esc(nm(lo[0]))}. Zo houd je geld over.</p>'
    body = (f'<h2>Wat kost het?</h2><ul class="links"><li>Ontbijt en lunch: {eur(lo[1])} per week</li><li>7 avondmaaltijden uit het <a href="/maaltijden/weekmenu/">goedkope weekmenu</a>: {eur(avond_pp)} per week</li></ul>'
            + '<h2>Goedkope studentenmaaltijden</h2><ul class="links"><li><a href="/maaltijden/goedkoop-avondeten/">De 10 goedkoopste maaltijden</a></li><li><a href="/maaltijden/vegan/">🌱 Vegan maaltijden</a> (vaak extra goedkoop)</li><li><a href="/maaltijden/eiwitrijk/">💪 Eiwitrijk voor sporters</a></li><li><a href="/maaltijden/pasta/">Pasta</a> en <a href="/maaltijden/rijst-en-noedels/">rijst en noedels</a></li></ul>'
            + _tips + faq_html(faq) + '<p><a href="/eten-voor-50-euro-per-week/">Eten voor 50 euro per week</a> · <a href="/goedkoopste-supermarkt/">Goedkoopste supermarkt</a></p>')
    schrijf("/studentenboodschappen/", page("/studentenboodschappen/", f"Studentenboodschappen: goedkoop eten vanaf {eur(b1)} per week ({MAAND})", f"Goedkoop eten als student: met de echte prijzen van vandaag ongeveer {eur(b1)} per week bij {nm(lo[0])}. Met goedkope maaltijden, weekmenu en bespaartips.", head, body, [cld, faq_ld(faq)]))
    made.append(("/studentenboodschappen/", "0.7"))

# ---------- Prijsindex: worden boodschappen duurder? (uit data/historie.json) ----------
def pct_nl(x, d=1): return (f"{x:+.{d}f}".replace(".", ",")) + "%"
try:
    _dg = HIST.get("dagen", []); _tm = HIST.get("termen", {})
    def _dagmed(t):
        out = []
        for i in range(len(_dg)):
            vals = sorted(v[i] for v in _tm.get(t, {}).values() if i < len(v) and v[i])
            out.append(statistics.median(vals) if len(vals) >= 3 else None)
        return out
    _bt = [(t, q) for t, q, u in PAKKET if t in _tm]
    _reeks = {t: _dagmed(t) for t, _ in _bt}
    _bt = [(t, q) for t, q in _bt if any(_reeks[t])]  # producten zonder metingen bij 3+ winkels vallen af
    _mand = []
    _laatst = {}
    for i, d in enumerate(_dg):  # ontbreekt een product op een dag, dan telt de vorige meting
        for t, _ in _bt:
            if _reeks[t][i]: _laatst[t] = _reeks[t][i]
        if len(_laatst) == len(_bt): _mand.append((d, sum(_laatst[t] * q for t, q in _bt)))
    print("prijsindex:", len(_mand), "dagen;", [t for t, _ in _bt if t not in _laatst])
    if len(_mand) >= 20:
        per_m = {}
        for d, v in _mand: per_m.setdefault(d[:7], []).append(v)
        mnd = [(m, statistics.mean(v)) for m, v in sorted(per_m.items())]
        basis = mnd[0][1]; laatst = mnd[-1][1]; verschil = (laatst / basis - 1) * 100
        MN = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"]
        _sinds = MN[int(mnd[0][0][5:]) - 1]
        # Sprongen van meer dan 2,5% op één dag komen door uitbreiding van de prijsbronnen (meer producten per winkel), niet door de markt:
        # de verandering rekenen we dan pas vanaf de laatste sprong, en met minder dan 14 dagen daarna noemen we geen percentage.
        _br = [i for i in range(1, len(_mand)) if abs(_mand[i][1] / _mand[i - 1][1] - 1) > .025]
        _seg = _mand[_br[-1]:] if _br else _mand
        if _br:
            basis = _seg[0][1]; laatst = _seg[-1][1]; _sinds = kortdag(_seg[0][0])
            verschil = (laatst / basis - 1) * 100 if len(_seg) >= 14 else None
        _breuk_txt = ('<p class="note"><b>Let op:</b> op ' + ", ".join(kortdag(_mand[i][0]) for i in _br)
                      + ' zijn we meer producten per supermarkt gaan vergelijken (eigen prijzen uit de webwinkels). Daardoor vinden we vaker een goedkopere variant. '
                      'De sprong in de lijn op die dag komt door die uitbreiding, niet doordat boodschappen goedkoper werden. Daarom rekenen we de verandering pas vanaf de laatste uitbreiding.</p>') if _br else ""
        _vtxt = f", {pct_nl(verschil)} ten opzichte van {_sinds}" if verschil is not None else ""
        # stijgers en dalers per product: eerste 14 meetdagen tegen de laatste 14
        bew = []
        for t, st_ in _tm.items():
            r = _dagmed(t); a0 = [x for x in r[:14] if x]; a1 = [x for x in r[-14:] if x]
            if len(a0) >= 7 and len(a1) >= 7 and t in PICKED:
                ch_ = statistics.median(a1) / statistics.median(a0) - 1
                if abs(ch_) < .4 and len(st_) >= 4: bew.append((t, ch_))
        stijg = sorted(bew, key=lambda x: -x[1])[:10]; daal = sorted(bew, key=lambda x: x[1])[:10]
        # grafiek (inline SVG)
        W, H = 640, 220; vs = [v for _, v in _mand]; lo_, hi_ = min(vs) * .98, max(vs) * 1.02
        pts = " ".join(f"{20 + i * (W - 40) / (len(_mand) - 1):.1f},{H - 20 - (v - lo_) / (hi_ - lo_) * (H - 40):.1f}" for i, (_, v) in enumerate(_mand))
        svg = (f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Prijs van het boodschappenmandje per dag" style="max-width:640px;display:block"><polyline fill="none" stroke="#0e7c4a" stroke-width="3" points="{pts}"/>'
               f'<text x="20" y="14" font-size="13" fill="currentColor">{eur(hi_ / 1.02)}</text><text x="20" y="{H - 4}" font-size="13" fill="currentColor">{kortdag(_mand[0][0])}</text><text x="{W - 20}" y="{H - 4}" font-size="13" text-anchor="end" fill="currentColor">{kortdag(_mand[-1][0])}</text></svg>')
        mrows = "".join(f'<tr><td>{MN[int(m[5:]) - 1]} {m[:4]}</td><td class="p">{eur(v)}</td><td class="p">{"" if _br else pct_nl((v / basis - 1) * 100)}</td></tr>' for m, v in mnd)
        # Prijs per basisproduct per maand (middelste prijs per kilo, liter of stuk van alle supermarkten), voor wie de cijfers wil overnemen.
        _eh = {t: u for t, q, u in PAKKET}; _mk = [m for m, _ in mnd][-4:]
        def _pm(t, m):
            v = [x for d, x in zip(_dg, _reeks[t]) if x and d[:7] == m]
            return statistics.mean(v) if v else None
        _ehn = {"kg": "kilo", "l": "liter", "st": "stuk"}
        # Alleen linken naar productpagina's die echt gebouwd worden (anders 404, bv. paprika, thee, cola, wasmiddel).
        _pilink = lambda t: f'<a href="/vergelijk/{slug(t)}/">{esc(cap(t))}</a>' if t in PICKED else esc(cap(t))
        prows = ""
        for t, _ in _bt:
            vals = [_pm(t, m) for m in _mk]
            ch_ = f'{pct_nl((vals[-1] / vals[0] - 1) * 100)}' if vals[0] and vals[-1] and len(_mk) > 1 and not _br else ""
            prows += (f'<tr><td>{_pilink(t)} <small>per {_ehn.get(_eh.get(t), _eh.get(t) or "stuk")}</small></td>'
                      + "".join(f'<td class="p">{eur(v) if v else "–"}</td>' for v in vals) + f'<td class="p">{ch_}</td></tr>')
        ptabel = (f'<h2>Prijs per product per maand</h2><div class="tblwrap"><table class="ptable"><caption class="sr">Gemiddelde middelste prijs per kilo, liter of stuk van {len(_bt)} basisboodschappen</caption><thead><tr><th>Product</th>'
                  + "".join(f'<th style="text-align:right">{MN[int(m[5:]) - 1][:3]} {m[2:4]}</th>' for m in _mk) + '<th style="text-align:right">Verschil</th></tr></thead><tbody>' + prows + '</tbody></table></div>'
                  f'<p class="note">Per product de middelste gewone prijs (zonder aanbiedingen) van alle supermarkten, gemiddeld over de maand. Bron: boodschappenvergelijk.nl, overnemen mag met bronvermelding en link. Zie ook <a href="/zo-vergelijken-wij/">zo vergelijken wij</a>.</p>')
        PI_STAND = {"n": len(_bt), "laatst": laatst, "verschil": verschil, "sinds": _sinds}
        # Open cijfers voor andere sites (o.a. Bespaarvriend): stand van het mandje, sinds de laatste bronwissel.
        try:
            os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
            json.dump({"bijgewerkt": _mand[-1][0], "producten": len(_bt), "mand": round(laatst, 2),
                       "verschil_pct": round(verschil, 1) if verschil is not None else None, "sinds": _seg[0][0],
                       "bronwissels": [_mand[i][0] for i in _br], "reeks": [[d, round(v, 2)] for d, v in _seg],
                       "bron": BASE + "/prijsindex/", "licentie": "Overnemen mag met bronvermelding en link naar boodschappenvergelijk.nl"},
                      open(os.path.join(OUT, "data", "prijsindex.json"), "w"), ensure_ascii=False)
        except Exception as _e: print("prijsindex.json overgeslagen:", _e)
        lijstje = lambda xs: "".join(f'<li>{_pilink(t)}: <b>{pct_nl(c * 100, 0)}</b></li>' for t, c in xs)
        richting = ("duurder" if verschil > 0.5 else "goedkoper" if verschil < -0.5 else "ongeveer even duur") if verschil is not None else ""
        ch, cld = crumbs(("Besparen", "/besparen/"), ("Prijsindex", None))
        faq = [("Worden boodschappen duurder?", (f"Ons vaste mandje van {len(_bt)} basisboodschappen kost nu gemiddeld {eur(laatst)}{_vtxt}. Boodschappen zijn in die periode dus {richting} geworden." if verschil is not None else f"Ons vaste mandje van {len(_bt)} basisboodschappen kost nu gemiddeld {eur(laatst)}. Omdat we kort geleden meer producten zijn gaan vergelijken, is de periode daarna nog te kort voor een betrouwbare trend.")),
               ("Hoe meten jullie dit?", "Elke dag slaan we per product de prijs per kilo, liter of stuk op bij alle supermarkten. Voor de index nemen we per product de middelste prijs van alle supermarkten en rekenen we een vast mandje uit. Aanbiedingen tellen niet mee, zodat je de gewone prijzen ziet."),
               ("Wat zegt het CBS?", f"Het CBS meet de inflatie voor alle uitgaven, ook voedsel. Onze index is kleiner (alleen basisboodschappen), maar we werken hem meerdere keren per week bij; deze stand is van {DATUM}.")]
        head = ch + f'<h1>Worden boodschappen duurder? Prijsindex {MAAND}</h1><p class="lead">Een vast mandje van {len(_bt)} basisboodschappen kost nu gemiddeld <b>{eur(laatst)}</b>{_vtxt}. Elke dag gemeten bij alle supermarkten.</p>'
        body = (f'<h2>Het mandje per dag</h2>{svg}<div class="tblwrap"><table class="ptable"><thead><tr><th>Maand</th><th style="text-align:right">Gemiddeld</th><th style="text-align:right">Verschil</th></tr></thead><tbody>{mrows}</tbody></table></div>' + ptabel
                + _breuk_txt + ("" if _br else f'<h2>Het meest duurder geworden</h2><ul class="links">{lijstje(stijg)}</ul><h2>Het meest goedkoper geworden</h2><ul class="links">{lijstje(daal)}</ul>') + 
                ("" if _br else f'<p class="note">Vergelijking van de eerste 14 meetdagen ({kortdag(_dg[0])} en verder) met de laatste 14. Middelste prijs per kilo, liter of stuk van alle supermarkten, zonder aanbiedingen.</p>')
                + faq_html(faq) + '<p><a href="/besparen/">Zo bespaar je toch →</a></p>')
        schrijf("/prijsindex/", page("/prijsindex/", f"Worden boodschappen duurder? Prijsindex {MAAND}" + (f": {pct_nl(verschil)}" if verschil is not None else ""), f"Onze dagelijkse prijsindex van {len(_bt)} basisboodschappen bij alle supermarkten: nu {eur(laatst)}{_vtxt}." + ("" if _br else " Met de grootste stijgers en dalers."), head, body, [cld, {"@context": "https://schema.org", "@type": "Dataset", "name": "Prijsindex boodschappen Nederland", "description": f"Dagelijkse prijs van een vast mandje van {len(_bt)} basisboodschappen: per product de middelste prijs per kilo, liter of stuk van alle supermarkten, zonder aanbiedingen.", "url": BASE + "/prijsindex/", "temporalCoverage": f"{_mand[0][0]}/{_mand[-1][0]}", "dateModified": VANDAAG, "spatialCoverage": "Nederland", "inLanguage": "nl-NL", "isAccessibleForFree": True, "license": BASE + "/gebruiksvoorwaarden/", "creator": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/"}}, faq_ld(faq)]))
        made.append(("/prijsindex/", "0.8"))
        print("/prijsindex/:", pct_nl(verschil) if verschil is not None else "geen trend (bronuitbreiding)", len(_mand), "dagen")
except Exception as e:
    print("prijsindex overgeslagen:", e)

_ARCH = []  # maandarchief: pas zinvol zodra er maanden met alleen verse eigen prijzen zijn

# ---------- Prijsrapport van de maand: wat werd de afgelopen 30 dagen duurder en goedkoper? ----------
try:
    _dg = HIST.get("dagen", []); _tm = HIST.get("termen", {})
    if len(_dg) >= 40:
        _nu_d = datetime.date.fromisoformat(_dg[-1])
        _i0 = max(i for i, d in enumerate(_dg) if datetime.date.fromisoformat(d) <= _nu_d - datetime.timedelta(days=30))
        # Valt er een bronuitbreiding (sprong in de prijsindex) binnen de 30 dagen, dan zijn de verschillen niet betrouwbaar.
        _rbreuk = None
        try:
            if _br and _mand[_br[-1]][0] > _dg[_i0]: _rbreuk = _mand[_br[-1]][0]
        except NameError: pass
        if _rbreuk:
            _volg = datetime.date.fromisoformat(_rbreuk) + datetime.timedelta(days=30)
            ch, cld = crumbs(("Prijsindex", "/prijsindex/"), ("Prijsrapport", None))
            schrijf("/prijsrapport/", page("/prijsrapport/", "Prijsrapport boodschappen: wat werd duurder en goedkoper?",
                    f"Maandelijks prijsrapport van boodschappenvergelijk.nl: wat werd de afgelopen 30 dagen duurder en goedkoper bij {AANTAL} supermarkten.",
                    ch + "<h1>Prijsrapport: wat werd duurder?</h1>",
                    f'<p>Op {kortdatum(_rbreuk)} zijn we veel meer producten per supermarkt gaan vergelijken, met eigen prijzen uit de webwinkels. Prijzen van vóór en na die dag zijn daardoor niet eerlijk naast elkaar te leggen. '
                    f'Het volgende rapport met betrouwbare cijfers over 30 dagen staat hier vanaf {kortdatum(_volg.isoformat())}.</p>'
                    '<ul class="links"><li><a href="/goedkoopste-supermarkt/">Goedkoopste supermarkt van vandaag</a></li><li><a href="/prijsindex/">Prijsindex</a><a href="/merkproducten/">Merkproducten</a></li><li><a href="/aanbiedingen/">Aanbiedingen van deze week</a></li></ul>', [cld]))
            made.append(("/prijsrapport/", "0.5"))
            print("/prijsrapport/: bronuitbreiding op", _rbreuk, "- volgend rapport vanaf", _volg)
            raise StopIteration
        def _venster(r, i, n=5):
            v = [x for x in r[max(0, i - n + 1):i + 1] if x]
            return statistics.median(v) if len(v) >= 3 else None
        bew, perw = [], {}
        for t, st_ in _tm.items():
            if t not in PICKED or len(st_) < 4: continue
            r = _dagmed(t); a0, a1 = _venster(r, _i0), _venster(r, len(_dg) - 1)
            if a0 and a1:
                c = a1 / a0 - 1
                if abs(c) < .4: bew.append((t, c, a0, a1))
        # per winkel: het vaste mandje (zelfde producten als de prijsindex) toen en nu
        for w_ in {w for t, _ in _bt for w in _tm.get(t, {})}:
            s0 = s1 = 0; ok = True
            for t, q in _bt:
                r = _tm.get(t, {}).get(w_) or []
                v0, v1 = _venster(r, _i0), _venster(r, len(_dg) - 1)
                if not v0 or not v1: ok = False; break
                s0 += v0 * q; s1 += v1 * q
            if ok and s0: perw[w_] = (s0, s1)
        if len(bew) >= 20:
            stijg = sorted([b_ for b_ in bew if b_[1] > .02], key=lambda x: -x[1])[:12]
            daal = sorted([b_ for b_ in bew if b_[1] < -.02], key=lambda x: x[1])[:12]
            gem = statistics.median(c for _, c, _, _ in bew) * 100
            n_op = sum(1 for b_ in bew if b_[1] > .02); n_af = sum(1 for b_ in bew if b_[1] < -.02)
            MN = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"]
            mnd_naam = f"{MN[_nu_d.month - 1]} {_nu_d.year}"
            van = kortdatum(_dg[_i0]); tot = kortdatum(_dg[-1])
            rij = lambda xs: "".join(f'<tr><td><a href="/vergelijk/{slug(t)}/">{esc(cap(t))}</a></td><td class="p">{eur(a0)}</td><td class="p">{eur(a1)}</td><td class="p"><b>{pct_nl(c * 100, 0)}</b></td></tr>' for t, c, a0, a1 in xs)
            tab = lambda xs: f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Product</th><th style="text-align:right">{van}</th><th style="text-align:right">{tot}</th><th style="text-align:right">Verschil</th></tr></thead><tbody>{rij(xs)}</tbody></table></div>'
            wr = sorted(perw.items(), key=lambda kv: kv[1][1] / kv[1][0])
            wtab = ("<h2>Per supermarkt: het vaste mandje</h2><div class=\"tblwrap\"><table class=\"ptable\"><thead><tr><th>Supermarkt</th><th style=\"text-align:right\">Verschil</th></tr></thead><tbody>"
                    + "".join(f'<tr><td>{esc(NAMEN.get(w_, w_))}</td><td class="p"><b>{pct_nl((v[1] / v[0] - 1) * 100)}</b></td></tr>' for w_, v in wr)
                    + "</tbody></table></div><p class=\"note\">Zelfde vaste boodschappen als in de <a href=\"/prijsindex/\">prijsindex</a>, per winkel het voordeligste vergelijkbare product.</p>") if len(perw) >= 3 else ""
            lead = (f"Hoe veranderden de boodschappenprijzen de afgelopen 30 dagen ({van} tot {tot})? Van {len(bew)} producten werden er <b>{n_op} duurder</b> en <b>{n_af} goedkoper</b>; "
                    f"de middelste verandering is {pct_nl(gem)}.")
            body = (f'<h2>Duurder geworden</h2>{tab(stijg)}' if stijg else "") + (f'<h2>Goedkoper geworden</h2>{tab(daal)}' if daal else "") + wtab + (
                f'<p class="note">Per product de middelste prijs per kilo, liter of stuk van alle supermarkten (het voordeligste vergelijkbare product per winkel), gemiddeld over een paar meetdagen om toevallige uitschieters weg te halen. '
                f'Aanbiedingen tellen mee. Bijgewerkt op {DATUM}. <a href="/zo-vergelijken-wij/">Zo vergelijken wij</a></p>'
                + ('<h2>Eerdere maanden</h2><ul class="links">' + "".join(f'<li><a href="/prijsrapport/{m}/">Prijsmonitor {esc(n)}</a>: {pct_nl(g)}, goedkoopst bij {esc(w)}</li>' for m, n, g, w in reversed(_ARCH)) + '</ul>' if _ARCH else '') + 
                '<h2>Meer</h2><ul class="links"><li><a href="/prijsindex/">Prijsindex: worden boodschappen duurder?</a></li><li><a href="/goedkoopste-supermarkt/">Goedkoopste supermarkt</a></li><li><a href="/besparen/">Besparen op boodschappen</a></li></ul>'
                '<p class="note">Je mag dit rapport vrij overnemen met een bronvermelding en link naar boodschappenvergelijk.nl.</p>')
            faq = [("Werden boodschappen de afgelopen maand duurder?", f"Van {len(bew)} vergeleken producten werden er {n_op} duurder en {n_af} goedkoper; de middelste verandering is {pct_nl(gem)}."),
                   ("Wat werd het meest duurder?", f"{cap(stijg[0][0])}: {pct_nl(stijg[0][1] * 100, 0)}." if stijg else "Geen product werd duidelijk duurder."),
                   ("Wat werd het meest goedkoper?", f"{cap(daal[0][0])}: {pct_nl(daal[0][1] * 100, 0)}." if daal else "Geen product werd duidelijk goedkoper.")]
            ch, cld = crumbs(("Prijsindex", "/prijsindex/"), (f"Prijsrapport {mnd_naam}", None))
            schrijf("/prijsrapport/", page("/prijsrapport/", f"Prijsrapport {mnd_naam}: wat werd duurder en goedkoper?",
                    f"Boodschappen in {mnd_naam}: {n_op} producten duurder, {n_af} goedkoper (middelste verandering {pct_nl(gem)}). De grootste stijgers en dalers bij {AANTAL} supermarkten.",
                    ch + f"<h1>Prijsrapport {esc(mnd_naam)}: wat werd duurder?</h1><p class=\"lead\">{lead}</p>", body + faq_html(faq), [cld, faq_ld(faq),
                    {"@context": "https://schema.org", "@type": "Dataset", "name": f"Prijsrapport boodschappen {mnd_naam}", "url": BASE + "/prijsrapport/", "inLanguage": "nl-NL",
                     "description": f"Prijsveranderingen van {len(bew)} supermarktproducten bij {AANTAL} Nederlandse supermarkten: {n_op} duurder, {n_af} goedkoper, middelste verandering {pct_nl(gem)}.",
                     "creator": {"@type": "Person", "name": "Erik Beltman"}, "publisher": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/"},
                     "dateModified": datetime.date.today().isoformat(), "isAccessibleForFree": True, "license": f"{BASE}/gebruiksvoorwaarden/", "spatialCoverage": "Nederland",
                     "variableMeasured": "Prijsverandering per product in procenten"}], og_title=f"Prijsrapport {mnd_naam}"))
            made.append(("/prijsrapport/", "0.7"))
            print("/prijsrapport/:", len(bew), "producten,", n_op, "duurder,", n_af, "goedkoper")
except StopIteration:
    pass
except Exception as e:
    print("prijsrapport overgeslagen:", e)

# ---------- Seizoen: Sinterklaas en kerst ----------
PAG_SLUGS = {slug(t) for t in PICKED}
def seizoenpagina(path, kort, h1, title, lead, termen, woorden, faq, extra="", boven="", lead_extra="", faq_voor=(), acties_html=None):
    ts = [t for t in termen if t in PICKED]
    if len(ts) < 4: return
    acties = sorted([o for o in OFFERS if any(re.search(r"\b" + w, o["n"].lower()) for w in woorden)], key=lambda o: -o.get("pct", 0))[:24]
    top, n_top = winnaar(ts)
    ch, cld = crumbs(("Feestdagen", "/feestdagen/"), (kort, None))
    head = ch + f'<h1>{esc(h1)}</h1><p class="lead">{lead_extra or lead + " Nu het vaakst het goedkoopst: <b>" + esc(nm(top)) + "</b>."}</p>'
    faq = [*faq_voor, (f"Waar zijn {kort.lower()}-boodschappen het goedkoopst?", f"Op {DATUM} is {nm(top)} bij {n_top} van de {len(ts)} vergeleken producten het voordeligst."), *faq,
           ("Hoe actueel zijn de prijzen?", f"Deze pagina is bijgewerkt op {DATUM}, met de prijzen en aanbiedingen van de webshops van de supermarkten. In de app op de startpagina zie je elke dag de nieuwste prijzen.")]
    # Allergievriendelijk: per product een glutenvrije en/of lactosevrije variant (als die er is), en alle zulke feestproducten.
    def _var(rx, kw):
        arr = [p for p in prods if stores[p[0]].get("count") and rx.search(p[1]) and re.search(r"\b" + re.escape(kw), p[1].lower())]
        return sorted(arr, key=lambda p: eff(p))[:2]
    def _vtxt(arr): return "".join(f'<span class="sub">{esc(p[1])} · {esc(nm(p[0]))} · {eur(eff(p))}</span>{addbtn(p, p[1])}' for p in arr) or '<span class="sub">nog niet gevonden</span>'
    arij, alle_v = "", {}
    class _VGZ:  # zelfde vorm als een regex: .search(naam)
        search = staticmethod(lambda n: is_vegan(n))
    for t in ts:
        kws = [w for w in norm(t) if len(w) > 3 and w not in ("gevulde", "roomboter", "naturel")] or norm(t)[:1]
        def _var2(rx): 
            arr = [p for p in prods if stores[p[0]].get("count") and rx.search(p[1]) and all(re.search(r"\b" + re.escape(w), p[1].lower()) for w in kws) and not re.search(r"\bfish\b|\bburger\b", p[1].lower())]
            return sorted(arr, key=lambda p: eff(p))[:2]
        g_, l_, v_ = _var2(GV_RE), _var2(LV_RE), _var2(_VGZ)
        for p in g_ + l_ + v_: alle_v[id(p)] = p
        if g_ or l_ or v_: arij += f'<tr><td><b>{esc(cap(t))}</b></td><td>🌾 {_vtxt(g_)}</td><td>🥛 {_vtxt(l_)}</td><td>🌱 {_vtxt(v_)}</td></tr>'
    # Hoofdgerechten voor wie geen vlees, zuivel of gluten eet: complete maaltijden met prijs per supermarkt.
    def _mli(m): return f'<li><a href="/maaltijden/{m["slug"]}/"><b>{esc(m["naam"])}</b></a> <span class="sub">{eur(m["rang"][0][1]["tot"])} voor 4 personen bij {esc(nm(m["rang"][0][0]))} · {m["kcal"]} kcal p.p.</span></li>'
    _feestvoorkeur = ("stoof", "curry", "massaman", "shepherd", "linzenstoof", "ratatouille", "aubergine", "risotto", "paella", "lasagne", "jachtschotel", "ovenschotel", "zalm", "bolognese", "puttanesca", "quinoa", "pompoen")
    _fv = lambda m: (0 if any(w in m["slug"] for w in _feestvoorkeur) else 1, m["rang"][0][1]["tot"])
    _vgm = sorted([m for m in MAAL if m.get("vegan")], key=_fv)[:5]
    _lvm = sorted([m for m in MAAL if m.get("lactosevrij") and not m.get("vegan")], key=_fv)[:5]
    _gvm = sorted([m for m in MAAL if m.get("glutenvrij") and m not in _vgm and m not in _lvm], key=_fv)[:4]
    _feestmaal = ((f'<h3>Een feestelijk hoofdgerecht zonder vlees, zuivel of gluten</h3>'
                   + (f'<p><b>🌱 Vegan</b> <a href="/maaltijden/vegan/">alle vegan maaltijden</a></p><ul class="links">' + "".join(_mli(m) for m in _vgm) + '</ul>' if _vgm else "")
                   + (f'<p><b>🥛 Lactosevrij</b> <a href="/maaltijden/lactosevrij/">alle lactosevrije maaltijden</a></p><ul class="links">' + "".join(_mli(m) for m in _lvm) + '</ul>' if _lvm else "")
                   + (f'<p><b>🌾 Glutenvrij</b> <a href="/maaltijden/glutenvrij/">alle glutenvrije maaltijden</a></p><ul class="links">' + "".join(_mli(m) for m in _gvm) + '</ul>' if _gvm else "")))
    extra_v = [p for p in prods if stores[p[0]].get("count") and (GV_RE.search(p[1]) or LV_RE.search(p[1]) or is_vegan(p[1])) and any(re.search(r"\b" + w, p[1].lower()) for w in woorden) and id(p) not in alle_v][:30]
    allerg = ((f'<h2>Glutenvrij, lactosevrij of vegan vieren</h2><p class="note">Per product een glutenvrije (🌾), lactosevrije (🥛) of vegan (🌱) variant, de goedkoopste eerst. Controleer bij een allergie altijd het etiket.</p>'
               f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Product</th><th>Glutenvrij</th><th>Lactosevrij</th><th>Vegan</th></tr></thead><tbody>{arij}</tbody></table></div>' if arij else "")
              + (f'<h3>Meer glutenvrije, lactosevrije en vegan feestproducten</h3><div class="tblwrap"><table class="ptable"><tbody>' + "".join(f'<tr><td>{labels(p[1])}<b>{esc(p[1])}</b><span class="sub">{esc(nm(p[0]))} · {esc(p[4] or "")}</span>{addbtn(p, p[1])}</td><td class="p">{tag(eff(p))}</td></tr>' for p in sorted(extra_v, key=eff)) + '</tbody></table></div>' if extra_v else "")
              + _feestmaal + '<p><a href="/glutenvrij/">Alle glutenvrije boodschappen</a> · <a href="/lactosevrij/">Alle lactosevrije boodschappen</a> · <a href="/vegan/">Alle vegan boodschappen</a></p>')
    body = (boven + f'<h2>Prijzen per product</h2>{cat_tabel(ts)}' + allerg
            + (acties_html if acties_html is not None else (f'<h2>{kort}-aanbiedingen</h2><p class="note">{nlg(len(acties))} acties die nu of binnenkort lopen.</p><ul class="offers" id="grid">' + "".join(offer_card(o) for o in acties) + "</ul>" if acties else ""))
            + extra + faq_html(faq) + '<a class="cta" href="/">Maak je boodschappenlijst</a>')
    _il = {"@context": "https://schema.org", "@type": "ItemList", "name": h1, "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/vergelijk/{slug(t)}/", "name": cap(t)} for i, t in enumerate(ts) if slug(t) in PAG_SLUGS] if "PAG_SLUGS" in globals() else []}
    schrijf(path, page(path, title, re.sub(r"<[^>]+>", "", lead_extra or lead), head, body, [cld, faq_ld(faq)] + ([_il] if _il["itemListElement"] else []), og_title=h1))
    made.append((path, "0.8"))
    print(path, len(ts), "producten,", len(acties), "acties")
seizoenpagina("/sinterklaas/", "Sinterklaas", "Sinterklaas: pepernoten, chocoladeletters en speculaas vergelijken",
    f"Pepernoten en chocoladeletters: waar het goedkoopst? ({MAAND})",
    "Pepernoten, kruidnoten, chocoladeletters, speculaas, marsepein en taai taai bij alle supermarkten naast elkaar, op prijs per kilo.",
    ["pepernoten", "kruidnoten", "chocolade kruidnoten", "chocoladeletter", "speculaas", "gevulde speculaas", "speculaasbrokken", "taai taai", "marsepein",
     "schuimpjes", "amandelstaaf", "chocolade munten", "borstplaat", "speculaaspasta", "gemberkoek"],
    ["pepernot", "kruidnot", "chocoladeletter", "chocolade letter", "speculaas", "marsepein", "taai", "schuimpjes", "sint", "amandelsta", "borstplaat"],
    [("Wat is het verschil tussen pepernoten en kruidnoten?", "Kruidnoten zijn de kleine, harde, ronde koekjes met speculaaskruiden. Echte pepernoten zijn zachter en taaier, gemaakt met roggemeel en anijs. In de winkel heten kruidnoten vaak ook pepernoten."),
     ("Hoe vergelijk je pepernoten eerlijk?", "Op prijs per kilo: zakken verschillen veel in gewicht. Op deze pagina staat per product de voordeligste verpakking per kilo.")])
_KJ = datetime.date.fromisoformat(VANDAAG).year + (1 if VANDAAG[5:] > "12-26" else 0)
# Kerstmandje: vast kerstdiner voor 4 personen, bij elke build bij alle supermarkten doorgerekend (KERSTPAKKET in vergelijk.py).
# Andere sites doen zo'n mandje één keer per jaar in een paar winkels; hier bij elke build opnieuw.
def _controleer_pakket(naam, res):
    # Harde controle bij elke build: klopt er iets niet, dan stopt de build en blijft de vorige (goede) versie online.
    tots = [round(r["tot"], 2) for r in res]
    assert tots == sorted(tots), f"{naam}: volgorde klopt niet {tots}"
    for r in res:
        som = round(sum(c for _, c, _, _ in r["regels"]), 2)
        assert abs(som - round(r["tot"], 2)) < 0.02, f"{naam}: totaal {r['tot']} bij {stores[r['si']]['id']} is niet de som van de producten ({som})"
        assert 0 < r["tot"] < 500, f"{naam}: onwaarschijnlijk totaal {r['tot']}"
_KM, _KM_LEAD, _KM_FAQ = "", "", ()
if len(KERST) >= 3:
    _controleer_pakket("Kerstmandje", KERST)
    _kq = {t: (q, u) for t, q, u in KERSTPAKKET}
    _kw, _kd = KERST[0], KERST[-1]
    _hoev = lambda t: f"{str(_kq[t][0]).replace('.', ',')} {'liter' if _kq[t][1] == 'l' else 'kilo' if _kq[t][1] == 'kg' else 'stuks'}"
    _rijen = "".join(f'<tr><td>{i + 1}</td><td><a href="/supermarkt/{stores[r["si"]]["id"]}/">{esc(nm(r["si"]))}</a></td><td class="p">{tag(r["tot"])}</td><td>{"goedkoopst" if i == 0 else "+ " + eur(r["tot"] - _kw["tot"])}</td></tr>' for i, r in enumerate(KERST))
    _inh = "".join(f'<li>{esc(cap({"pate": "paté"}.get(t, t)))} ({_hoev(t)}): {esc(p[1])}, {eur(c)}</li>' for t, c, p, _ in _kw["regels"])
    _KM = (f'<h2 id="kerstmandje">Ons kerstmandje: kerstdiner voor 4 personen</h2>'
           f'<p>{len(KERSTTERMEN)} vaste kerstboodschappen, van soep en pasteitjes tot zalm, cava en glühwein. Meerdere keren per week opnieuw doorgerekend bij {len(KERST)} supermarkten, steeds met het goedkoopste vergelijkbare product. Aanbiedingen tellen mee.</p>'
           f'<div class="tblwrap"><table class="ptable"><thead><tr><th>#</th><th>Supermarkt</th><th>Kerstmandje</th><th>Verschil</th></tr></thead><tbody>{_rijen}</tbody></table></div>'
           f'<p>Bij {esc(nm(_kw["si"]))} betaal je {eur(_kd["tot"] - _kw["tot"])} minder dan bij {esc(nm(_kd["si"]))}. Per persoon is dat vanaf {eur(_kw["tot"] / 4)}.</p>'
           f'<p><a class="btn" href="/?lijst={quote("~".join(KERSTTERMEN), safe="~")}&bron=kerstmandje#lijst">🛒 Zet het kerstmandje op mijn lijst</a></p>'
           f'<p class="hint" style="margin-top:-6px">Alle {len(KERSTTERMEN)} kerstboodschappen in één tik op je boodschappenlijst. Daar zie je meteen waar je hele lijst het goedkoopst is en kun je alles aanpassen.</p>'
           f'<details class="panel"><summary>Wat zit er in het kerstmandje bij {esc(nm(_kw["si"]))}?</summary><ul>{_inh}</ul></details>'
           f'<p class="note">Bijgewerkt op {DATUM}. Supermarkten waar niet alle producten online te vinden zijn, tellen niet mee. <a href="/zo-vergelijken-wij/">Zo vergelijken wij</a></p>')
    # Prijsverloop richting kerst (data/kerstmandje.json, elke ochtend gemeten door de prijzen-bot). Pas tonen na een week meten.
    try: _kh = json.load(open(os.path.join(ROOT, "data", "kerstmandje.json")))["dagen"]
    except Exception: _kh = {}
    _kd_ = sorted(d for d in _kh if d[:4] == VANDAAG[:4])
    if len(_kd_) >= 2 and (datetime.date.fromisoformat(_kd_[-1]) - datetime.date.fromisoformat(_kd_[0])).days >= 7:
        _d0, _d1 = _kd_[0], _kd_[-1]
        _vr = sorted([(w, _kh[_d0][w], _kh[_d1][w]) for w in _kh[_d1] if w in _kh[_d0]], key=lambda x: x[2])
        if len(_vr) >= 3:
            _gem0 = sum(a for _, a, _ in _vr) / len(_vr); _gem1 = sum(b for _, _, b in _vr) / len(_vr); _pc = (_gem1 / _gem0 - 1) * 100
            _rv = "".join(f'<tr><td>{esc(NAMEN.get(w, w))}</td><td class="p">{eur(a)}</td><td class="p">{eur(b)}</td><td>{"+ " if b > a else "− " if b < a else ""}{eur(abs(b - a)) if b != a else "gelijk"}</td></tr>' for w, a, b in _vr)
            _KM += (f'<h2>Wordt het kerstdiner duurder richting kerst?</h2>'
                    f'<p>We meten het kerstmandje elke ochtend. Sinds {kortdag(_d0)} is het gemiddeld <b>{f"{abs(_pc):.1f}".replace(".", ",")}% {"duurder" if _pc > 0 else "goedkoper"}</b> geworden'
                    + (" (vooral door aanbiedingen die beginnen of aflopen)." if abs(_pc) >= 1 else ", dus vrijwel gelijk.") + '</p>'
                    f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Supermarkt</th><th>{kortdag(_d0)}</th><th>{kortdag(_d1)}</th><th>Verschil</th></tr></thead><tbody>{_rv}</tbody></table></div>')
    _KM_LEAD = (f"Ons kerstmandje voor 4 personen ({len(KERSTTERMEN)} vaste kerstboodschappen) kost op {DATUM} <b>{eur(_kw['tot'])} bij {esc(nm(_kw['si']))}</b> en {eur(_kd['tot'])} bij {esc(nm(_kd['si']))}. "
                "Daaronder alle kersthapjes, gourmet, wild en bubbels per supermarkt.")
    _KM_FAQ = ((f"Wat kost een kerstdiner voor 4 personen?", f"Ons kerstmandje met {len(KERSTTERMEN)} vaste boodschappen (soep, paté, pasteitjes met ragout, zalm, kipfilet, krieltjes, appelmoes, slagroom, cava en glühwein) kost op {DATUM} {eur(_kw['tot'])} bij {nm(_kw['si'])}, dat is {eur(_kw['tot'] / 4)} per persoon. Bij {nm(_kd['si'])} kost hetzelfde mandje {eur(_kd['tot'])}."),
               ("Welke supermarkt is het goedkoopst met kerst?", f"Voor ons kerstmandje is dat op {DATUM} {nm(_kw['si'])} ({eur(_kw['tot'])}), gevolgd door {nm(KERST[1]['si'])} ({eur(KERST[1]['tot'])}) en {nm(KERST[2]['si'])} ({eur(KERST[2]['tot'])}). De volgorde kan elke dag veranderen door aanbiedingen."))
# Drie kant-en-klare kerstmenu's (KERSTMENUS in vergelijk.py): totaalprijs per supermarkt en alles in één tik op je lijst.
def _menu_html(m):
    _controleer_pakket(m["naam"], m["res"])
    r0, rl = m["res"][0], m["res"][-1]
    _q = {t: (q, u) for t, q, u in m["pakket"]}
    _h = lambda t: f"{str(_q[t][0]).replace('.', ',')} {'liter' if _q[t][1] == 'l' else 'kilo' if _q[t][1] == 'kg' else 'stuks'}"
    rij = "".join(f'<tr{"  class=best" if i == 0 else ""}><td>{i + 1}</td><td><a href="/supermarkt/{stores[r["si"]]["id"]}/">{esc(nm(r["si"]))}</a></td><td class="p">{tag(r["tot"])}</td><td>{eur(r["tot"] / 4)}</td><td>{"<b>goedkoopst</b>" if i == 0 else "+ " + eur(r["tot"] - r0["tot"])}</td></tr>' for i, r in enumerate(m["res"]))
    inh = "".join(f'<li>{esc(cap(t))} ({_h(t)}): {esc(p[1])}, {eur(c)}</li>' for t, c, p, _ in r0["regels"])
    return (f'<hr style="border:0;border-top:1px solid #ddd;margin:22px 0 6px"><h3 id="menu-{m["slug"]}">{m["emoji"]} {esc(m["naam"])}: goedkoopst bij {esc(nm(r0["si"]))} ({eur(r0["tot"])})</h3>'
            f'<p>Met {esc(", ".join(m["termen"][:-1]) + " en " + m["termen"][-1])}. Voor 4 personen, dat is {eur(r0["tot"] / 4)} per persoon. Bij {esc(nm(rl["si"]))} betaal je voor hetzelfde menu {eur(rl["tot"])}.</p>'
            f'<div class="tblwrap"><table class="ptable"><caption style="text-align:left;font-weight:700;padding:4px 0">{m["emoji"]} {esc(m["naam"])}: totaalprijs voor 4 personen</caption><thead><tr><th>#</th><th>Supermarkt</th><th>Totaal</th><th>P.p.</th><th>Verschil</th></tr></thead><tbody>{rij}</tbody></table></div>'
            f'<p><a class="btn" href="/?lijst={quote("~".join(m["termen"]), safe="~")}&bron=kerstmenu-{m["slug"]}#lijst">🛒 Zet dit menu op mijn lijst</a></p>'
            f'<details class="panel"><summary>Wat zit erin bij {esc(nm(r0["si"]))}?</summary><ul>{inh}</ul></details>')
_MENUS = ""
if KERSTMENUS:
    _MENUS = ('<h2 id="kerstmenus">Kant-en-klare kerstmenu\'s met totaalprijs</h2>'
              f'<p>Kies een menu en zie meteen wat het hele diner kost bij elke supermarkt. Met één tik staan alle ingrediënten op je boodschappenlijst. Bijgewerkt op {DATUM}, aanbiedingen tellen mee.</p>'
              '<p class="hint">' + " · ".join(f'<a href="#menu-{m["slug"]}">{m["emoji"]} {esc(m["naam"])}</a>' for m in KERSTMENUS) + (' · <a href="#kerstmandje">🎄 Klassiek kerstmandje</a>' if _KM else "") + '</p>'
              + "".join(_menu_html(m) for m in KERSTMENUS)
              + '<div class="panel"><p style="margin:0"><b>🚗 Twee winkels langs?</b> Zet een menu op je lijst: staat het totaal bij twee supermarkten samen duidelijk lager, dan zie je bij je lijst onder <b>Slim combineren</b> precies wat je waar haalt en hoeveel je bespaart. Bij een grote kerstinkoop scheelt dat al snel een paar tientjes.</p></div>')
    _KM_FAQ = (*_KM_FAQ, ("Wat kost een kerstmenu bij de supermarkt?", "Op " + DATUM + ": " + "; ".join(f"{m['naam'].lower()} vanaf {eur(m['res'][0]['tot'])} bij {nm(m['res'][0]['si'])}" for m in KERSTMENUS) + ". Alle menu's zijn voor 4 personen, met de aanbiedingen van deze week."))
# Kerstmenu: feestelijke hoofdgerechten uit de complete maaltijden (recept op de originele site), met de goedkoopste supermarkt.
_KH = ["stoofvlees", "hachee-met-rode-kool", "runderstoof-spek-knolselderij", "procureur-stoofschotel", "kogelbiefstuk-romige-aardappeltjes",
       "kalkoenfilet-groene-groenten", "zalm-broccoli-krieltjes", "varkenshaas-pasta-pesto", "vegan-linzenstoof-spinazie"]
_kh = [m for s_ in _KH for m in MAAL if m["slug"] == s_ and m.get("rang")]
_KERSTMENU = ('<h2>Kerstmenu: feestelijke hoofdgerechten met prijs</h2>'
              '<p>Wat kost het hoofdgerecht voor 4 personen? Per gerecht de goedkoopste supermarkt, met alle ingrediënten doorgerekend. Het recept staat op de originele receptensite.</p>'
              '<ul class="links">' + "".join(f'<li><a href="/maaltijden/{m["slug"]}/"><b>{esc(m["naam"])}</b></a> <span class="sub">{eur(m["rang"][0][1]["tot"])} voor 4 personen bij {esc(nm(m["rang"][0][0]))}'
                                             + "".join(f', {eur(r_[1]["tot"])} bij {esc(nm(r_[0]))}' for r_ in [r_ for r_ in m["rang"][1:] if stores[r_[0]]["id"] not in BIO_WINKELS][-1:]) + '</span></li>' for m in _kh) + '</ul>'
              '<p class="note">Voorgerecht en dessert: tomatensoep, pasteitjes met ragout en slagroom zitten in <a href="#kerstmandje">ons kerstmandje</a> hierboven. '
              'Meer gerechten: <a href="/maaltijden/">alle complete maaltijden</a> · <a href="/maaltijden/weekmenu/">goedkoop weekmenu</a>.</p>') if len(_kh) >= 3 else (
              '<h2>Kerstmenu met prijs per supermarkt</h2><p>Liever een compleet menu? Bekijk de <a href="/maaltijden/">complete maaltijden</a> of het <a href="/maaltijden/weekmenu/">goedkope weekmenu</a> met boodschappenlijst.</p>')
_kerstdag = datetime.date(_KJ, 12, 25); _nog = (_kerstdag - datetime.date.fromisoformat(VANDAAG)).days
_KM_LEAD_NU = (_KM_LEAD + (f" Nog {_nog} dagen tot kerst." if 1 < _nog <= 40 else " Morgen is het kerst." if _nog == 1 else "")) if _KM_LEAD else ""
# Gourmetten per persoon: uitgerekend met de goedkoopste gourmetschotel van vandaag (150 tot 200 gram vlees per persoon).
_gs = PICKED.get("gourmetschotel")
_gpk = vgl_unit(_gs[0][1]) if _gs and vgl_eh(_gs[0][1]) == "kg" and id(_gs[0][1]) not in SLECHT.get("gourmetschotel", ()) else None
_GOURMET_A = ((f"Reken op 150 tot 200 gram vlees per persoon. De voordeligste gourmetschotel kost op {DATUM} {eur(_gpk)} per kilo bij {nm(_gs[0][0])}; "
               f"dat is {eur(_gpk * .15)} tot {eur(_gpk * .2)} per persoon. Daar komen sauzen, stokbrood en salade nog bij.") if _gpk else
              "Reken op 150 tot 200 gram vlees per persoon. Hierboven zie je per supermarkt de voordeligste gourmetschotel, met de prijs per kilo.")
# Kerstaanbiedingen per thema. Alleen eten en drinken voor de feestdagen: geen dierenvoer, wc-blokken, deo, planten of cadeaupapier.
_K_UIT = re.compile(r"\bkat|katten|\bhond|vogel|vetbol|dobar|sheba|whiskas|felix|perfect fit|vitakraft|adventuros|gourmet gold|gourmet nature|catsticks|beefstick"
                    r"|glorix|ambi pur|\bwc\b|toilet|deo|\baxe\b|geurkaars|kaars|hallmark|cadeaupapier|hangpakje|kerststuk|arrangement|boeket|potterie|kerstpot|rendierpot"
                    r"|\bden in\b|koelkast|toaster|\bsint\b|magnum|solero|gedecoreerde kerstboom|kersttafel|glazen|olvarit|gourmetstel|fondue set|\blay'?s\b|hertog jan|wasmiddel|shampoo|douche")
_K_THEMA = [
    ("🥩", "Gourmet, vlees en vis", r"gourmet|rollade|\bherten|\bhert\b|wildzwijn|\bwild\b|kalkoen|varkenshaas|ossenhaas|biefstuk|beenham|zalm|garnal|kreeft|mosselen|oester|fondue|raclette|eendenborst|lamsrack|parelhoen"),
    ("🍞", "Kerststol, kerstbrood en gebak", r"stol|kerstbrood|tulband|kerstkrans|banket|amandelsta|oliebol|appelflap|bladerdeegbakjes|pasteibakjes|kerstdonut|tompouce|kerstboom (?:gevulde koek|chinois)|chinois"),
    ("🥂", "Wijn, bubbels en alcoholvrij", r"champagne|\bcava\b|prosecco|gl[uü]hwein|cr[eé]mant|\bwijn|\bport\b|kinderchampagne|kerstbier|no[eë]l|mousserend|alcoholvrije? (?:bubbels|wijn|prosecco)"),
    ("🍫", "Chocolade en kerstkransjes", r"bonbon|pralin|kerstkransjes|kerstkoek|kerstchocolade|kerstman|kerstbal|kerstklok|kerstpingu|kerststerren|kerstboomkoek|kerstbomen|schuimpjes|kerst lollies"),
    ("🧀", "Hapjes en borrel", r"borrel|tapas|toast|blini|pat[eé]\b|tapenade|olijven|jam[oó]n|serrano|ib[eé]rico|bruschetta|kaasplank|\bbrie\b|camembert|bitterbal|mini snacks|feesthapjes|truffel"),
    ("🍨", "Kersttoetjes en ijs", r"tiramisu|ijstaart|slagroomijs|ijssalon|\bijs\b|cr[eè]me br[uû]l[eé]e|mousse|bavarois|parfait|dessert|panna cotta|kerstpudding"),
]
def _kerst_acties():
    gezien, blokken, n = set(), [], 0
    for emo, kop, rx in _K_THEMA:
        r_ = re.compile(rx)
        arr = []
        for o in OFFERS:
            nam = o["n"].lower()
            if (o.get("c") == "Huisdieren" or o.get("c") == "Huishouden") or _K_UIT.search(nam): continue
            # Aldi-huismerk "GOURMET" zegt niets over gourmetten: naam zonder dat merk bekijken.
            kaal_ = re.sub(r"^gourmet\s+", "", nam) if o["s"] == "aldi" else nam
            if r_.search(kaal_) and (o["s"], nam) not in gezien and not any(x["s"] == o["s"] and x["n"].lower() == nam for x in arr): arr.append(o)
        # Echte feestproducten (gourmet, rollade, wild, kalkoen, fondue) eerst, daarna de grootste korting.
        arr.sort(key=lambda o: (not re.search(r"gourmet|rollade|\bherten|\bwild|kalkoen|fondue|raclette|kerst|stol\b", o["n"].lower()), -o.get("pct", 0)))
        arr = arr[:6]
        for o in arr: gezien.add((o["s"], o["n"].lower()))
        if arr:
            n += len(arr)
            blokken.append(f'<h3>{emo} {kop}</h3><ul class="offers">' + "".join(offer_card(o) for o in arr) + "</ul>")
    if not blokken: return ""
    return (f'<h2 id="kerstaanbiedingen">Kerstaanbiedingen</h2><p class="note">{n} acties voor het kerstdiner die nu of binnenkort lopen, per soort, de grootste korting eerst. '
            'Gewone aanbiedingen staan op <a href="/aanbiedingen/">alle aanbiedingen</a>.</p>' + "".join(blokken))
_KERST_ACTIES = _kerst_acties()
seizoenpagina("/kerst/", "Kerst", f"Kerstboodschappen {_KJ}: kerstdiner en kersthapjes per supermarkt vergelijken",
    f"Kerstboodschappen {_KJ}: goedkoop kerstdiner per supermarkt",
    "Gourmetschotels, rollade, hertenbiefstuk, kaasfondue, zalm, garnalen, kerststol en bubbels bij alle supermarkten naast elkaar.",
    ["gourmetschotel", "rollade", "hertenbiefstuk", "kaasfondue", "zalmfilet", "garnalen", "paté", "kerststol", "amandelstaaf", "oliebollen", "appelflappen",
     "champagne", "cava", "prosecco", "glühwein", "advocaat"],
    ["kerst", "gourmet", "fondue", "rollade", "hert", "wild", "kalkoen", "stol", "champagne", "cava", "prosecco", "glühwein", "oliebol"],
    [("Wat kost gourmetten per persoon?", _GOURMET_A),
     ("Hoe vergelijk ik kerstboodschappen en gourmetpakketten?", "Gebruik de kerstmenu's bovenaan: per menu zie je de totaalprijs bij elke supermarkt en zet je alles in één tik op je lijst. Losse producten zoals rollade, gourmetschotels, hertenbiefstuk en zalm vergelijken we op prijs per kilo, dus ook als de verpakkingen verschillen. Tijdelijke luxe kerstproducten tellen mee zolang ze in de webshop van de supermarkt staan; zijn ze uitverkocht of uit het assortiment, dan vallen ze vanzelf weg."),
     ("Wanneer komen de kerstaanbiedingen?", "De meeste supermarkten starten de kerstacties in de weken voor kerst; de grootste kortingen op vlees, vis en drank zie je meestal in de laatste week. Deze pagina werkt dagelijks bij."),
     ("Wanneer kun je kerstboodschappen het beste doen?", "Houdbare dingen (wijn, cava, blikken, paté, kerststol) kun je nu al kopen als ze in de aanbieding zijn. Vlees, vis en verse groente koop je liever pas een paar dagen voor kerst; in de laatste week voor kerst is het in de winkel vaak het drukst."),
     (f"Zijn supermarkten open met kerst {_KJ}?", f"Eerste kerstdag ({kortdag(_kerstdag.isoformat())}) en tweede kerstdag zijn veel supermarkten dicht of korter open, maar steeds meer filialen zijn wel open. Dat verschilt per winkel en per gemeente; kijk in de winkelzoeker op de site van je eigen supermarkt. Op kerstavond sluiten veel winkels eerder.")],
    boven=_MENUS + _KM, lead_extra=_KM_LEAD_NU, faq_voor=_KM_FAQ,
    extra=_KERSTMENU, acties_html=_KERST_ACTIES)
# Oliebollen: antwoord uit de prijzen van vandaag (goedkoopste en tweede winkel per stuk), i.p.v. alleen "hierboven".
# Search Console: "welke supermarkt heeft de lekkerste oliebollen" op plek 3, 0 klikken; mensen willen weten waar ze heen moeten.
def _oliebol_antw():
    _alg = "Oliebollen uit de supermarkt verschillen veel in prijs per stuk. Hierboven zie je per supermarkt de voordeligste zak; vlak voor oud en nieuw komen er vaak extra acties bij."
    _pk = PICKED.get("oliebollen") or []
    if not _pk: return _alg
    _si, _p = _pk[0]; _pu = per(*toon_unit(_p))
    _a = f"Op {DATUM} het voordeligst bij {nm(_si)}: {_p[1]} voor {eur(eff(_p))}" + (f" ({_pu})" if _pu else "") + "."
    if len(_pk) > 1:
        _si2, _p2 = _pk[1]; _pu2 = per(*toon_unit(_p2))
        _a += f" Daarna {nm(_si2)}: {eur(eff(_p2))}" + (f" ({_pu2})" if _pu2 else "") + "."
    return _a + " Vlak voor oud en nieuw komen er vaak extra acties bij; deze pagina werkt elke dag bij."
# Jaartal van de jaarwisseling (in januari nog de vorige): mensen zoeken op "oud en nieuw 2026", "oliebollen 2026".
_OJ = datetime.date.fromisoformat(VANDAAG).year - (1 if VANDAAG[5:7] == "01" else 0)
seizoenpagina("/oud-en-nieuw/", "Oud en nieuw", f"Oud en nieuw {_OJ}: oliebollen, champagne en krat bier vergelijken",
    f"Oud en nieuw {_OJ}: oliebollen, champagne en bier vergelijken",
    f"Oud en nieuw {_OJ}: oliebollen, appelflappen, champagne, cava, prosecco, krat bier, chips en borrelhapjes bij alle supermarkten naast elkaar.",
    ["oliebollen", "appelflappen", "champagne", "cava", "prosecco", "pils krat 24 flesjes", "pils blikjes 33 cl tray 24", "chips naturel", "chips paprika", "nootjes", "bitterballen", "kaasstengels", "advocaat"],
    ["oliebol", "appelflap", "champagne", "cava", "prosecco", "krat", "bitterbal", "kaasstengel", "borrel"],
    [("Waar koop je oliebollen het goedkoopst?", _oliebol_antw()),
     ("Wanneer zijn de oud-en-nieuwacties?", "De meeste supermarkten hebben hun oud-en-nieuwacties in de laatste week van december. Deze pagina werkt dagelijks bij.")])

seizoenpagina("/ramadan/", "Ramadan", "Ramadan en Suikerfeest: iftar-boodschappen vergelijken",
    f"Ramadan boodschappen: dadels, linzen en halal vlees goedkoop ({MAAND})",
    "Dadels, linzen, kikkererwten, bulgur, couscous, lamsvlees, merguez, hummus, Turks brood, filodeeg en noten voor de iftar en het Suikerfeest, bij alle supermarkten naast elkaar.",
    ["dadels", "medjoul dadels", "rode linzen", "kikkererwten", "bulgur", "couscous", "vermicelli", "lamsrack", "lamskotelet", "merguez", "hummus", "tahin", "olijven",
     "turks brood", "filodeeg", "griekse yoghurt", "verse munt", "honing", "pistachenoten", "amandelen", "walnoten", "rozijnen"],
    ["dadel", "linzen", "kikkererwt", "bulgur", "couscous", "lams", "merguez", "halal", "hummus", "tahin", "filo", "turks", "pistache", "baklava"],
    [("Wanneer is de Ramadan in 2027?", "De Ramadan begint naar verwachting rond 8 februari 2027 en duurt ongeveer 30 dagen; het Suikerfeest valt dan rond 10 maart 2027. De precieze data hangen af van de maan."),
     ("Waar koop je halal vlees in de supermarkt?", "Halal kip, gehakt en vleeswaren vind je onder andere bij Albert Heijn, Jumbo, Lidl, Dirk en PLUS. Op onze pagina halal boodschappen staan ze naast elkaar."),
     ("Wat eet je bij de iftar?", "Traditioneel breek je het vasten met dadels en water, gevolgd door soep (zoals linzensoep of harira) en een hoofdgerecht. Hierboven zie je waar de ingrediënten het goedkoopst zijn.")],
    extra='<h2>Halal koken tijdens de Ramadan</h2><ul class="links"><li><a href="/halal/">Halal boodschappen vergelijken</a></li><li><a href="/maaltijden/halal/">Halal maaltijden met prijs per supermarkt</a></li><li><a href="/maaltijden/weekmenu-halal/">📅 Halal weekmenu met boodschappenlijst</a></li><li><a href="/maaltijden/turkse-linzensoep/">Turkse linzensoep</a> · <a href="/maaltijden/linzendahl/">Dahl met rode linzen</a></li></ul>')
seizoenpagina("/chanoeka/", "Chanoeka", "Chanoeka: donuts, latkes en feestboodschappen vergelijken",
    f"Chanoeka boodschappen: donuts, rösti en appelmoes goedkoop ({MAAND})",
    "Voor Chanoeka eet je traditioneel gerechten met olie: sufganiot (donuts) en latkes (aardappelkoekjes) met appelmoes of zure room. Alle producten bij de supermarkten naast elkaar.",
    ["donuts", "rösti", "aardappelen", "uien", "eieren", "zonnebloemolie", "appelmoes", "zure room", "kaas", "zalmfilet"],
    ["donut", "rösti", "rosti", "appelmoes", "zure room"],
    [("Wanneer is Chanoeka in 2027?", "Chanoeka begint in 2027 op de avond van vrijdag 24 december en duurt acht dagen, tot en met zaterdag 1 januari 2028."),  # bron: hebcal.com/holidays/chanukah-2027
     ("Wat eet je met Chanoeka?", "Gerechten die in olie gebakken zijn, als herinnering aan het wonder van de olie: sufganiot (gevulde donuts) en latkes (aardappelkoekjes), vaak met appelmoes of zure room.")],
    extra='<h2>Koosjer koken</h2><p><a href="/koosjer/">Koosjer boodschappen en maaltijden</a> · <a href="/maaltijden/koosjer/">Koosjere maaltijden met prijs per supermarkt</a> · <a href="/maaltijden/weekmenu-koosjer/">Koosjer weekmenu</a></p>')
seizoenpagina("/pesach/", "Pesach", "Pesach: matzes en seiderboodschappen vergelijken",
    f"Pesach boodschappen: matzes en meer goedkoop ({MAAND})",
    "Matzes, eieren, aardappelen, appels, walnoten en kip voor de seideravond en de week van Pesach, bij alle supermarkten naast elkaar.",
    ["matzes", "matze crackers", "eieren", "aardappelen", "appels", "walnoten", "hele kip", "kippensoep", "zalmfilet", "uien", "winterpeen"],
    ["matze", "matzes", "matzo"],
    [("Wanneer is Pesach in 2027?", "Pesach begint in 2027 op de avond van 21 april (seideravond) en duurt tot en met 29 april."),
     ("Welke matzes zijn koosjer voor Pesach?", "Voor Pesach heb je matzes nodig met een hechsjer voor Pesach. Kijk op de verpakking; gewone matzes en matzecrackers zijn dat niet altijd.")],
    extra='<h2>Koosjer koken</h2><p><a href="/koosjer/">Koosjer boodschappen en maaltijden</a> · <a href="/maaltijden/koosjer/">Koosjere maaltijden</a> · <a href="/maaltijden/weekmenu-koosjer/">Koosjer weekmenu</a></p>')
seizoenpagina("/pasen/", "Pasen", "Pasen: paasontbijt en paasbrunch vergelijken",
    f"Paasontbijt goedkoop: eieren, croissants en meer ({MAAND})",
    "Eieren, croissants, krentenbollen, roomboter, jus d'orange, zalm, kaas, asperges en lamsvlees voor het paasontbijt en paasdiner, bij alle supermarkten naast elkaar.",
    ["eieren", "croissants", "krentenbollen", "roomboter", "sinaasappelsap", "zalmfilet", "jong belegen kaas", "hagelslag", "asperges", "lamsrack", "volkoren brood"],
    ["paas", "pasen", "eitjes", "croissant", "asperge"],
    [("Wanneer is Pasen in 2027?", "Eerste paasdag valt in 2027 op zondag 28 maart, tweede paasdag op maandag 29 maart."),
     ("Wanneer komen de paasaanbiedingen?", "De meeste supermarkten starten hun paasacties in de twee weken voor Pasen. Deze pagina werkt dagelijks bij.")])
seizoenpagina("/bbq/", "Barbecue", "Barbecue: BBQ-vlees, worstjes en houtskool vergelijken",
    f"BBQ goedkoop: vlees, worstjes en houtskool per supermarkt ({MAAND})",
    "Hamburgers, spareribs, saté, spiesjes, worstjes, stokbrood, kruidenboter, sauzen en houtskool voor de barbecue, bij alle supermarkten naast elkaar.",
    ["hamburgers", "spareribs", "kipsaté", "kipspiesjes", "braadworst", "merguez", "stokbrood", "kruidenboter", "maiskolven", "knoflooksaus", "barbecuesaus", "satesaus", "houtskool", "chips naturel"],
    ["bbq", "barbecue", "spies", "saté", "sate", "burger", "spareribs", "worst", "houtskool", "briket"],
    [("Wat kost een barbecue per persoon?", "Met vlees, stokbrood, sauzen en salade ben je in de supermarkt meestal 6 tot 10 euro per persoon kwijt. Hierboven zie je per product waar het het goedkoopst is."),
     ("Is een BBQ-pakket goedkoper?", "Niet altijd. Vergelijk de prijs per kilo: losse hamburgers, worstjes en saté zijn vaak voordeliger dan een kant-en-klaar pakket.")],
    extra='<h2>Vegan of halal barbecueën</h2><p><a href="/vegan/vlees/">🌱 Vegan burgers en worstjes</a> · <a href="/halal/">Halal vlees</a></p>')
seizoenpagina("/lunchtrommel/", "Lunchtrommel", "Lunchtrommel en schoolontbijt: goedkoop en gezond",
    f"Lunchtrommel goedkoop: brood, beleg en fruit vergeleken ({MAAND})",
    "Volkoren brood, krentenbollen, kaas, pindakaas, fruit, komkommer, rijstwafels en drinken voor het schoolontbijt en de lunchtrommel, bij alle supermarkten naast elkaar.",
    ["volkoren brood", "krentenbollen", "jong belegen kaas", "pindakaas", "hagelslag", "appels", "bananen", "komkommer", "halfvolle melk", "ontbijtkoek", "rijstwafels", "capri sun", "fruitbiscuit"],
    ["lunch", "ontbijt", "krentenbol", "rijstwafel", "capri", "brood"],
    [("Wanneer is het Nationaal Schoolontbijt?", "Het Nationaal Schoolontbijt is elk jaar begin november. Basisscholen in heel Nederland ontbijten dan samen in de klas."),
     ("Wat is een gezonde lunchtrommel?", "Volgens het Voedingscentrum: volkoren brood met mager beleg, een stuk groente of fruit en water of melk. Zoete drinkpakjes en koek kun je beter af en toe geven.")])

# ---------- Feestdagen: overzicht van de seizoenspagina's, het huidige feest bovenaan ----------
_md = int(VANDAAG[5:7]) * 100 + int(VANDAAG[8:10])
FEESTEN = [("/sinterklaas/", "🎁", "Sinterklaas", "Pepernoten, kruidnoten, chocoladeletters, speculaas, marsepein en taai taai per supermarkt.", 1001 <= _md <= 1205),
           ("/kerst/", "🎄", "Kerst", "Gourmetschotels, rollade, hertenbiefstuk, kaasfondue, zalm en bubbels voor het kerstdiner.", 1115 <= _md <= 1226),
           ("/oud-en-nieuw/", "🎆", "Oud en nieuw", "Oliebollen, appelflappen, champagne, krat bier en borrelhapjes.", _md >= 1210 or _md <= 101),
           ("/chanoeka/", "🕎", "Chanoeka", "Donuts, latkes (rösti), appelmoes en zure room voor het lichtjesfeest.", 1115 <= _md <= 1213),
           ("/ramadan/", "🌙", "Ramadan en Suikerfeest", "Dadels, linzen, halal vlees, Turks brood en noten voor de iftar.", 115 <= _md <= 312),
           ("/pasen/", "🐣", "Pasen", "Eieren, croissants, zalm en asperges voor het paasontbijt en paasdiner.", 301 <= _md <= 406),
           ("/pesach/", "🫓", "Pesach", "Matzes, eieren, appels en walnoten voor de seideravond.", 401 <= _md <= 430),
           ("/bbq/", "🍖", "Barbecue", "Hamburgers, spareribs, saté, worstjes en houtskool.", 501 <= _md <= 831)]
FEESTEN = [f for f in FEESTEN if os.path.exists(os.path.join(OUT, f[0].strip("/"), "index.html"))]
FEESTEN.sort(key=lambda f: not f[4])
ch, cld = crumbs(("Feestdagen", None))
head = ch + '<h1>Feestdagen: waar zijn de feestboodschappen het goedkoopst?</h1><p class="lead">Per feest de boodschappen bij alle supermarkten naast elkaar. Met de acties van nu.</p>'
body = ('<ul class="feesten">' + "".join(f'<li class="{"nu" if f[4] else ""}"><a href="{f[0]}"><span class="fi">{f[1]}</span><b>{esc(f[2])}</b>{"<span class=pill>nu</span>" if f[4] else ""}<span class="sub">{esc(f[3])}</span></a></li>' for f in FEESTEN) + "</ul>"
        + '<h2>Ook handig</h2><ul class="links"><li><a href="/maaltijden/weekmenu/">Goedkoop weekmenu met boodschappenlijst</a></li><li><a href="/aanbieding/krat-bier/">Krat bier aanbieding</a></li><li><a href="/aanbiedingen/">Alle aanbiedingen van deze week</a></li><li><a href="/goedkoopste-supermarkt/">De goedkoopste supermarkt</a></li></ul>')
schrijf("/feestdagen/", page("/feestdagen/", f"Feestdagen: Sinterklaas, kerst, Ramadan, Pasen en meer goedkoop ({MAAND})", f"Sinterklaas, kerst, oud en nieuw, Chanoeka, Ramadan, Pasen, Pesach en de barbecue: per feest de boodschappen bij alle supermarkten naast elkaar, met de acties van nu. Prijzen van {DATUM}.", head, body, [cld], actief="/feestdagen/"))
made.append(("/feestdagen/", "0.8"))

# ---------- Dieet en leefstijl: één eenvoudig overzicht ----------
_dt = [("🌾", "Glutenvrij", "/glutenvrij/", "/maaltijden/glutenvrij/", "Zonder tarwe, rogge en gerst: brood, pasta, koek en maaltijden."),
       ("🥛", "Lactosevrij", "/lactosevrij/", "/maaltijden/lactosevrij/", "Zonder melksuiker: melk, yoghurt, kaas en plantaardige varianten."),
       ("🌱", "Vegan", "/vegan/", "/maaltijden/vegan/", "Helemaal plantaardig: plantaardige melk, vegan kaas, vleesvervangers en tofu."),
       ("🍗", "Halal", "/halal/", "/maaltijden/halal/", "Halal vlees en kip, en maaltijden zonder varkensvlees en alcohol."),
       ("✡️", "Koosjer", "/koosjer/", "/maaltijden/koosjer/", "Maaltijden zonder varkensvlees en zonder vlees met zuivel."),
       ("💪", "Eiwitrijk", "/eiwitrijk/", "/maaltijden/eiwitrijk/", "De goedkoopste eiwitten en maaltijden met minstens 30 gram eiwit."),
       ("🥗", "Caloriearm", None, "/maaltijden/caloriearm/", "Avondmaaltijden met hoogstens 550 kcal per persoon."),
       ("⚠️", "Allergie", "/allergie/", "/maaltijden/glutenvrij/", "Glutenvrij, lactosevrij, zonder koemelk of zonder ei.")]
ch, cld = crumbs(("Dieet en leefstijl", None))
body = ('<ul class="feesten">' + "".join(f'<li><a href="{p_ or m_}"><span class="fi">{ic}</span><b>{esc(n_)}</b><span class="sub">{esc(t_)}</span></a></li>' for ic, n_, p_, m_, t_ in _dt) + '</ul>'
        + '<h2>Ook maaltijden per soort</h2><ul class="links">' + "".join(f'<li><a href="{m_}">{ic} {esc(n_)} maaltijden</a></li>' for ic, n_, p_, m_, t_ in _dt if n_ != "Allergie")
        + '<li><a href="/maaltijden/vegetarisch/">🥕 Vegetarische maaltijden</a></li></ul><p class="note">In de app kun je bij elke categorie ook op <b>⚙️ Filter</b> tikken om alleen glutenvrij, lactosevrij, vegan, halal, caloriearm of eiwitrijk te zien.</p>')
schrijf("/dieet/", page("/dieet/", "Dieet en leefstijl: glutenvrij, vegan en halal vergelijken", "Glutenvrij, lactosevrij, vegan, halal, koosjer, eiwitrijk en caloriearm: per dieet de producten en maaltijden met de goedkoopste supermarkt.",
    ch + "<h1>Dieet en leefstijl</h1><p class=\"lead\">Kies wat bij jou past. Je ziet de producten en maaltijden met de goedkoopste supermarkt.</p>", body, [cld]))
made.append(("/dieet/", "0.7"))

# ---------- Tips en contact: formulier met woordfilter ----------
ch, cld = crumbs(("Tips en contact", None))
_tip_faq = [("Wat gebeurt er met mijn tip?", "Ik lees elke tip zelf. Goede tips verwerk ik op de site: een ontbrekend product, een prijs die niet klopt of een lekker goedkoop recept. Zo wordt de site voor iedereen beter."),
            ("Moet ik mijn naam of e-mailadres invullen?", "Nee, dat mag leeg blijven. Wil je antwoord? Vul dan je e-mailadres in; ik gebruik het alleen om je terug te mailen."),
            ("Kan ik ook mailen?", "Ja: info@boodschappenvergelijk.nl."),
            ("Waarom wordt mijn bericht geweigerd?", "Berichten met vloeken, scheldwoorden of seksueel getinte woorden komen niet door. Pas je bericht aan en probeer het opnieuw.")]
_tip_form = """<form class="tipform" id="tipform" novalidate>
<label>Waar gaat het over?<select name="soort"><option value="tip">💡 Bespaartip of goedkoper product</option><option value="product">🛒 Product of winkel mist</option><option value="fout">⚠️ Fout gezien (prijs, product, link)</option><option value="idee">✨ Idee voor de site</option><option value="vraag">❓ Vraag</option><option value="anders">Iets anders</option></select></label>
<label>Je bericht<textarea name="bericht" rows="6" maxlength="1500" required placeholder="Bijvoorbeeld: bij Lidl is de halfvolle melk deze week goedkoper dan op de site staat."></textarea></label>
<div class="tiprij"><label>Naam <small>(mag leeg)</small><input name="naam" maxlength="60" autocomplete="name"></label><label>E-mail <small>(alleen als je antwoord wilt)</small><input name="email" type="email" maxlength="120" autocomplete="email"></label></div>
<label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
<p class="tipmelding" id="tipmelding" role="status" aria-live="polite"></p>
<button type="submit" class="btn">Versturen</button>
<p class="note">Ik bewaar alleen je bericht (en je naam en e-mail als je die invult). Geen cookies en geen nieuwsbrief.</p>
</form>
<script type="module">
import { verbodenWoorden } from "/woordfilter.mjs";
const f = document.getElementById("tipform"), m = document.getElementById("tipmelding"), t0 = Date.now();
const zeg = (t, goed) => { m.textContent = t; m.className = "tipmelding " + (goed ? "goed" : "fout"); };
f.bericht.addEventListener("input", () => { if (verbodenWoorden(f.bericht.value).length) zeg("Je bericht bevat woorden die we niet toestaan.", false); else if (m.classList.contains("fout")) zeg("", true); });
f.addEventListener("submit", async e => {
  e.preventDefault();
  const tekst = f.bericht.value.trim();
  if (tekst.length < 10) return zeg("Schrijf iets meer: minstens 10 tekens.", false);
  if (verbodenWoorden(tekst + " " + f.naam.value).length) return zeg("Je bericht bevat woorden die we niet toestaan. Pas het aan en probeer het opnieuw.", false);
  const knop = f.querySelector("button"); knop.disabled = true; knop.textContent = "Bezig…";
  try {
    const r = await fetch("/api/tip", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ soort: f.soort.value, bericht: tekst, naam: f.naam.value, email: f.email.value, website: f.website.value, pagina: document.referrer ? new URL(document.referrer).pathname : "", ms: Date.now() - t0 }) });
    const j = await r.json().catch(() => ({}));
    if (r.ok) { f.reset(); zeg("Dank je wel! Ik lees elke tip zelf en doe er echt iets mee.", true); try { window.goatcounter?.count?.({ path: "tip/verstuurd", title: "Tip verstuurd", event: true }); } catch (x) {} }
    else zeg(j.fout || "Versturen lukte niet. Probeer het later nog eens.", false);
  } catch (x) { zeg("Versturen lukte niet. Controleer je internetverbinding.", false); }
  knop.disabled = false; knop.textContent = "Versturen";
});
</script>"""
_tip_body = (_tip_form + '<h2>Waar kun je mee helpen?</h2><ul class="links"><li>Een product dat elders goedkoper is dan op de site</li><li>Een product, merk of supermarkt die je mist</li><li>Een prijs of product die niet klopt</li><li>Een lekker en goedkoop recept</li><li>Een idee om de site nog handiger te maken</li></ul>'
             + faq_html(_tip_faq))
schrijf("/tips/", page("/tips/", "Tips en contact: help boodschappen goedkoper te maken",
    "Heb je een bespaartip, mis je een product of winkel, of zie je een fout? Laat het weten via het tipsformulier van Boodschappenvergelijk. Gratis en zonder account.",
    ch + "<h1>💡 Heb jij een tip? Ik hoor het graag!</h1><p class=\"lead\">Ik maak deze site om iedereen te helpen besparen op boodschappen, gratis. Jouw tip helpt mij én alle andere bezoekers.</p>", _tip_body,
    [cld, faq_ld(_tip_faq), {"@context": "https://schema.org", "@type": "ContactPage", "name": "Tips en contact", "url": f"{BASE}/tips/",
     "mainEntity": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE, "email": "info@boodschappenvergelijk.nl"}}]))
made.append(("/tips/", "0.6"))

# ---------- Contact: formulier met onderwerpen; elk bericht gaat meteen naar de mailbox van Erik ----------
_c_opties = ('<option value="" selected disabled>Kies een onderwerp</option><option value="vraag">Vraag over de site</option><option value="fout">Fout in een prijs of product</option>'
             '<option value="product">Product of supermarkt mist</option><option value="idee">Tip of idee</option><option value="pers">Pers en media</option>'
             '<option value="samenwerking">Samenwerking</option><option value="privacy">Privacy en mijn gegevens</option><option value="anders">Overig</option>')
_c_form = (_tip_form.replace('id="tipform"', 'id="contactform"').replace('getElementById("tipform")', 'getElementById("contactform")')
           .replace(_tip_form[_tip_form.index('<select name="soort">') + len('<select name="soort">'):_tip_form.index('</select>')], _c_opties)
           .replace('Waar gaat het over?', 'Onderwerp')
           .replace('Bijvoorbeeld: bij Lidl is de halfvolle melk deze week goedkoper dan op de site staat.', 'Typ hier je bericht.')
           .replace('Dank je wel! Ik lees elke tip zelf en doe er echt iets mee.', 'Dank je wel! Je bericht is verstuurd. Heb je je e-mailadres ingevuld, dan krijg je antwoord.')
           .replace('const tekst = f.bericht.value.trim();', 'const tekst = f.bericht.value.trim();\n  if (!f.soort.value) return zeg("Kies eerst een onderwerp.", false);')
           .replace('path: "tip/verstuurd", title: "Tip verstuurd"', 'path: "contact/verstuurd", title: "Contactbericht verstuurd"')
           .replace('Geen cookies en geen nieuwsbrief.', 'Geen cookies en geen nieuwsbrief. Mailen kan ook: info@boodschappenvergelijk.nl.'))
assert '<option value="pers">' in _c_form and 'contactform' in _c_form
ch, cld = crumbs(("Contact", None))
_c_faq = [("Hoe snel krijg ik antwoord?", "Ik lees elk bericht zelf, meestal dezelfde dag. Vul je e-mailadres in als je antwoord wilt."),
          ("Kan ik ook gewoon mailen?", "Ja: info@boodschappenvergelijk.nl."),
          ("Ik ben journalist. Bij wie moet ik zijn?", "Kies het onderwerp Pers en media, of kijk op de pagina In de media.")]
schrijf("/contact/", page("/contact/", "Contact | Boodschappenvergelijk", "Neem contact op met Boodschappenvergelijk: een vraag, een fout in een prijs, pers, samenwerking of iets anders. Je bericht komt direct bij Erik.",
    ch + '<h1>Contact</h1><p class="lead">Kies een onderwerp en stuur je bericht. Het komt direct bij mij binnen.</p>', _c_form + faq_html(_c_faq),
    [cld, faq_ld(_c_faq), {"@context": "https://schema.org", "@type": "ContactPage", "name": "Contact", "url": f"{BASE}/contact/",
     "mainEntity": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE, "email": "info@boodschappenvergelijk.nl"}}]))
made.append(("/contact/", "0.5"))

# ---------- Gids thuisbezorgd met partneradvertenties (scripts/thuisbezorgd.py) ----------
import thuisbezorgd
thuisbezorgd.pagina(globals())

# ---------- Voor budgetcoaches en schuldhulpverlening ----------
_g = globals()
_heeft_bedrag = all(k in _g for k in ("bedrag", "lo", "_wm", "avond_pp"))
_hv_rows = ("".join(f'<tr><td><b>{n} {"persoon" if n == 1 else "personen"}</b></td><td class="p">{eur(bedrag(n, lo[1]))}</td><td class="p">{eur(bedrag(n, lo[1]) * 52 / 12)}</td></tr>' for n in (1, 2, 3, 4))
            if _heeft_bedrag else "")
ch, cld = crumbs(("Voor hulpverleners", None))
_hv_faq = [("Is het echt gratis?", "Ja, helemaal gratis en zonder abonnement."),
           ("Moet mijn klant een account maken?", "Nee. Er is geen account, geen e-mailadres en geen cookies nodig. De boodschappenlijst blijft alleen op de eigen telefoon of computer."),
           ("Kloppen de prijzen?", "De prijzen komen elke dag van de webshops van de supermarkten, inclusief aanbiedingen. In de winkel kan een prijs soms anders zijn; de kassa is leidend."),
           ("Mag ik naar de site verwijzen of hem in een folder zetten?", "Graag! Gebruik de tekst of de printversie op deze pagina. Een vraag of idee? Mail naar info@boodschappenvergelijk.nl."),
           ("Werkt het ook voor mensen die niet handig zijn met internet?", "Ja. Zoek een product, tik op + en je ziet welke winkel het goedkoopst is. De lijst kun je printen of via WhatsApp delen, zodat iemand anders kan meekijken.")]
_hv_deel = "Bespaar op je boodschappen. Op boodschappenvergelijk.nl zie je gratis bij welke supermarkt je boodschappen het goedkoopst zijn. Met weekmenu's en boodschappenlijst. Geen account nodig."
_hv_body = ('<div class="hvkaart"><h2>Wat heeft je klant eraan?</h2><ul>'
    f'<li><b>Prijzen van {AANTAL} supermarkten</b>, bijgewerkt op {DATUM}.</li>'
    '<li><b>Boodschappenlijst</b>: je ziet meteen welke winkel voor de hele lijst het goedkoopst is.</li>'
    + (f'<li><b>Goedkoop weekmenu</b>: 5 avondmaaltijden voor 4 personen voor {eur(_wm[0])}, met boodschappenlijst.</li>' if _heeft_bedrag else '<li><b>Goedkoop weekmenu</b> met boodschappenlijst.</li>')
    + '<li><b>Printen of delen</b> via WhatsApp.</li><li><b>Geen account, geen cookies</b>, geen gegevens.</li><li>Werkt op <b>elke telefoon</b> en kan als app op het beginscherm.</li></ul></div>'
    + (f'<h2>Wat kost eten per week?</h2><p>Zuinig eten bij de goedkoopste supermarkt, met de prijzen van {DATUM}. Ontbijt, lunch en 7 avondmaaltijden.</p>'
       f'<div class="tblwrap"><table class="ptable"><thead><tr><th>Huishouden</th><th style="text-align:right">Per week</th><th style="text-align:right">Per maand</th></tr></thead><tbody>{_hv_rows}</tbody></table></div>'
       '<p class="note">Drinken, snacks en verzorging tellen niet mee. <a href="/boodschappen-per-week/">Zo is het berekend</a>.</p>' if _hv_rows else "")
    + '<h2>Zo gebruik je het in een gesprek</h2><ol class="hvstap"><li><b>Open de site samen</b> op de telefoon van je klant.</li><li><b>Zet de vaste boodschappen op de lijst.</b> Of tik op “Start met 15 gewone weekboodschappen”.</li><li><b>Kijk welke winkel het goedkoopst is.</b> Kies eventueel alleen de winkels in de buurt.</li><li><b>Print de lijst</b> of deel hem, zodat je later samen kunt kijken.</li></ol>'
    + '<h2>Pagina’s om door te sturen</h2><ul class="links">'
      '<li><a href="/maaltijden/weekmenu/">📅 Goedkoop weekmenu met boodschappenlijst</a></li>'
      '<li><a href="/boodschappen-per-week/">💶 Wat kosten boodschappen per week?</a></li>'
      '<li><a href="/eten-voor-50-euro-per-week/">Eten voor 50 euro per week</a></li>'
      '<li><a href="/maaltijden/goedkoop-avondeten/">De 10 goedkoopste maaltijden</a></li>'
      '<li><a href="/besparen/">8 bespaartips met echte prijzen</a></li>'
      '<li><a href="/huismerk-of-a-merk/">Huismerk of A-merk: hoeveel scheelt het?</a></li>'
      '<li><a href="/aanbiedingen/">🔥 Aanbiedingen van deze week</a></li>'
      '<li><a href="/studentenboodschappen/">Studentenboodschappen</a></li>'
      '<li><a href="/allergie/">Boodschappen bij een allergie</a></li></ul>'
    + f'<h2>Tekst om te delen</h2><div class="hvdeel"><p id="hvtekst">{esc(_hv_deel)}</p><button type="button" class="btn" data-kopieer="hvtekst">📋 Kopieer tekst</button></div>'
    + '<h2>Folder om uit te printen</h2><p>Een A4’tje om mee te geven of op te hangen.</p><p><button type="button" class="btn btn-line" onclick="document.body.classList.add(\'printfolder\');window.print();setTimeout(()=>document.body.classList.remove(\'printfolder\'),500)">🖨️ Print de folder</button></p>'
    + f'<div class="folder"><p class="fkop">🛒 Goedkoper boodschappen doen?</p><p class="furl">boodschappenvergelijk.nl</p><ul><li>Zie bij welke supermarkt je boodschappen het goedkoopst zijn</li><li>Prijzen van {AANTAL} supermarkten, elke dag nieuw</li><li>Goedkope weekmenu’s met boodschappenlijst</li><li>Gratis, geen account nodig</li></ul><p class="fhoe"><b>Zo werkt het:</b> zoek een product, tik op <b>+</b> en zie waar je het minst betaalt.</p></div>'
    + faq_html(_hv_faq)
    + '<script>document.addEventListener("click",e=>{const b=e.target.closest("[data-kopieer]");if(!b)return;const t=document.getElementById(b.dataset.kopieer).textContent;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(()=>{b.textContent="✓ Gekopieerd"}).catch(()=>{const r=document.createRange();r.selectNodeContents(document.getElementById(b.dataset.kopieer));const s=getSelection();s.removeAllRanges();s.addRange(r)})});</script>')
schrijf("/voor-hulpverleners/", page("/voor-hulpverleners/", "Gratis boodschappentool voor budgetcoaches en schuldhulpverlening",
    f"Gratis hulpmiddel voor budgetcoaches, schuldhulpverleners en maatschappelijk werk: boodschappen vergelijken bij {AANTAL} supermarkten, weekmenu's met boodschappenlijst en echte bedragen per week. Geen account nodig.",
    ch + "<h1>Voor budgetcoaches en schuldhulpverlening</h1><p class=\"lead\">Een gratis hulpmiddel voor mensen met een krap budget. Geen account, geen cookies.</p>",
    _hv_body, [cld, faq_ld(_hv_faq)]))
made.append(("/voor-hulpverleners/", "0.8"))

# ---------- Boodschappen bij een allergie of intolerantie ----------
ch, cld = crumbs(("Dieet en leefstijl", "/dieet/"), ("Allergie", None))
_al = [("🌾", "Coeliakie of glutenintolerantie", "Glutenvrij brood, pasta, koek en meer.", [("/glutenvrij/", "Glutenvrije producten"), ("/maaltijden/glutenvrij/", "Glutenvrije maaltijden"), ("/maaltijden/weekmenu-glutenvrij/", "Glutenvrij weekmenu")]),
       ("🥛", "Lactose-intolerantie", "Lactosevrije melk, yoghurt en kaas.", [("/lactosevrij/", "Lactosevrije producten"), ("/maaltijden/lactosevrij/", "Lactosevrije maaltijden"), ("/maaltijden/weekmenu-lactosevrij/", "Lactosevrij weekmenu")]),
       ("🚫", "Koemelkallergie (zuivelvrij)", "Plantaardige melk, yoghurt, kaas en boter, zonder koemelk.", [("/vegan/melk/", "Plantaardige melk"), ("/vegan/yoghurt/", "Plantaardige yoghurt"), ("/vegan/kaas/", "Vegan kaas"), ("/vegan/boter/", "Plantaardige boter")]),
       ("🥚", "Ei-allergie (eivrij)", "Vegan producten en maaltijden zijn zonder ei.", [("/vegan/", "Vegan producten"), ("/maaltijden/vegan/", "Vegan maaltijden"), ("/maaltijden/weekmenu-vegan/", "Vegan weekmenu")])]
_al_faq = [("Waar koop je goedkoop glutenvrij?", "Op onze pagina glutenvrij staan alle glutenvrije producten van de supermarkten naast elkaar, per soort van goedkoop naar duur. Zo zie je in één keer waar je het minst betaalt."),
           ("Wat kun je eten bij een koemelkallergie?", "Plantaardige melk, yoghurt, kaas en boter zijn zonder koemelk. Ze staan per soort op onze vegan pagina’s, met de goedkoopste supermarkt. Let op: lactosevrij is níet hetzelfde als zuivelvrij; lactosevrije melk is nog steeds koemelk."),
           ("Is een vegan product ook eivrij?", "Ja, vegan producten bevatten geen ei, melk of andere dierlijke ingrediënten. Kijk bij een allergie wel altijd naar de waarschuwing ‘kan sporen bevatten’ op de verpakking."),
           ("Hoe weet de site of iets glutenvrij of lactosevrij is?", "We kijken naar de productnaam: staat er glutenvrij, lactosevrij of vegan in, dan tonen we het. We lezen het etiket niet. Controleer bij een allergie altijd de verpakking of de webshop."),
           ("Zijn er ook allergievrije feestboodschappen?", "Ja. Op de pagina’s voor Sinterklaas, Kerst en Pasen staat een tabel met glutenvrije, lactosevrije en vegan varianten van de feestproducten.")]
_al_body = ('<div class="letop"><b>Let op:</b> we kijken naar de productnaam, niet naar het etiket. Controleer bij een allergie altijd de verpakking.</div>'
    + '<ul class="alkaart">' + "".join(f'<li><p class="alkop">{ic} <b>{esc(t)}</b></p><p class="sub">{esc(u)}</p><p class="allinks">' + " · ".join(f'<a href="{h}">{esc(n)}</a>' for h, n in ls) + '</p></li>' for ic, t, u, ls in _al) + '</ul>'
    + '<h2>Feestdagen zonder allergenen</h2><ul class="links"><li><a href="/sinterklaas/">🎁 Sinterklaas</a>: glutenvrije en vegan pepernoten en chocoladeletters</li><li><a href="/kerst/">🎄 Kerst</a>: allergievrije varianten van het kerstdiner</li><li><a href="/feestdagen/">Alle feestdagen</a></li></ul>'
    + '<p class="note">In de app tik je bij een categorie op <b>⚙️ Filter</b> om alleen glutenvrij, lactosevrij of vegan te zien.</p>'
    + '<h2>Voor diëtisten en allergie-organisaties</h2><p>Verwijs gerust naar deze pagina. De site is gratis en zonder account. Vragen of tips: <a href="mailto:info@boodschappenvergelijk.nl">info@boodschappenvergelijk.nl</a>.</p>'
    + faq_html(_al_faq))
schrijf("/allergie/", page("/allergie/", "Boodschappen bij allergie: glutenvrij, zuivelvrij en eivrij",
    f"Voedselallergie of intolerantie? Vergelijk glutenvrije, lactosevrije, zuivelvrije (koemelkallergie) en eivrije producten bij {AANTAL} supermarkten en zie waar ze het goedkoopst zijn.",
    ch + "<h1>Boodschappen bij een allergie</h1><p class=\"lead\">Glutenvrij, lactosevrij, zonder koemelk of zonder ei. Zie per product waar het het goedkoopst is.</p>",
    _al_body, [cld, faq_ld(_al_faq)]))
made.append(("/allergie/", "0.8"))
exec(open(os.path.join(ROOT, "scripts", "weekbudget.py")).read())
exec(open(os.path.join(ROOT, "scripts", "kennisbank.py")).read())

# ---------- Merkproducten: hetzelfde product (merk, naam, inhoud) naast elkaar bij alle supermarkten ----------
# Alleen producten die bij minstens 3 supermarkten met actuele prijzen te koop zijn. Huismerken vallen af (die verschillen per winkel).
MERK_N = 0
MERK_MIN_INDEX = 5  # pas vanaf zoveel supermarkten in Google
import collections
try:
    _HUIS = re.compile(r"^(ah|albert heijn|jumbo|plus|dirk|1 de beste|hoogvliet|deka|dekamarkt|spar|poiesz|vomar|lidl|aldi|ekoplaza|perfekt|everyday|excellent|basic|delicieux|smaakt)\b")
    _EENH = {"g": ("g", 1), "gr": ("g", 1), "gram": ("g", 1), "kg": ("g", 1000), "kilo": ("g", 1000), "ml": ("ml", 1), "cl": ("ml", 10), "l": ("ml", 1000), "liter": ("ml", 1000), "lt": ("ml", 1000),
             "st": ("st", 1), "stuk": ("st", 1), "stuks": ("st", 1), "stk": ("st", 1)}
    _STOPW = {"de", "het", "een", "en", "met", "van", "in", "voor", "pak", "fles", "blik", "zak", "doos", "pot", "stuks", "stuk", "x"}
    def _maat(u):
        u = (u or "").lower().replace(",", ".")
        m = re.match(r"^\s*(?:(\d+)\s*x\s*)?(\d+(?:\.\d+)?)\s*([a-z]+)", u)
        if not m: return "st1" if re.search(r"per stuk|^stuk", u) else None
        e = _EENH.get(m.group(3))
        return f"{e[0]}{round(int(m.group(1) or 1) * float(m.group(2)) * e[1])}" if e else None
    def _msleutel(n, u):
        ms = _maat(u)
        if not ms: return None
        n = n.lower().replace("&", " ").replace("'", "")
        n = re.sub(r"\d+(?:[.,]\d+)?\s*(?:x\s*\d+(?:[.,]\d+)?\s*)?(g|gr|gram|kg|ml|cl|l|liter|st|stuks)\b", " ", n)
        t = [w for w in re.findall(r"[a-zà-ü0-9]+", n) if w not in _STOPW]
        if len(t) < 2 or _HUIS.match(" ".join(t)): return None
        return " ".join(sorted(set(t))) + "|" + ms
    _vers = set()
    for st_ in stores:
        _dt = st_.get("dt")
        try:
            if st_["id"] == "aldi" or not _dt or (datetime.date.fromisoformat(VANDAAG) - datetime.date.fromisoformat(str(_dt)[:10])).days <= 21: _vers.add(st_["id"])
        except Exception: _vers.add(st_["id"])
    _mg = {}
    for p_ in prods:
        sid = stores[p_[0]]["id"]
        if sid not in _vers or not p_[3]: continue
        k = _msleutel(p_[1], p_[4])
        if not k: continue
        cur = _mg.setdefault(k, {}).get(sid)
        if not cur or eff(p_) < eff(cur): _mg[k][sid] = p_
    _mp = {k: v for k, v in _mg.items() if len(v) >= 3}
    # Naam en slug: de meest voorkomende schrijfwijze, plus de inhoud
    _gebruikt, _merklijst = set(), []
    for k, v in sorted(_mp.items(), key=lambda kv: -len(kv[1])):
        rij = sorted(v.values(), key=eff)
        namen = collections.Counter(p_[1].strip() for p_ in rij)
        naam = max(namen.items(), key=lambda kv: (kv[1], sum(c.isupper() for c in kv[0][:1])))[0]
        inh = collections.Counter((p_[4] or "").strip() for p_ in rij).most_common(1)[0][0]
        sl = slug(naam + " " + inh) if inh and slug(inh) not in slug(naam) else slug(naam)
        if not sl or sl in _gebruikt: continue
        _gebruikt.add(sl)
        lo, hi = eff(rij[0]), eff(rij[-1])
        winst = (hi - lo) / hi * 100 if hi else 0
        _w = [nm(p_[0]) for p_ in rij if eff(p_) <= lo + .004]
        wn = _w[0] if len(_w) == 1 else ", ".join(_w[:-1]) + " en " + _w[-1]
        _merklijst.append((naam, inh, sl, wn, lo, len(rij)))
        titel_ = f"{naam}{(' ' + inh) if inh and slug(inh) not in slug(naam) else ''}"
        trs = "".join(f'<tr{" class=win" if i == 0 else ""}><td><span class="shop">{esc(nm(p_[0]))}</span> <a href="{esc(plink(p_))}" rel="nofollow noopener" target="_blank" data-out="{stores[p_[0]]["id"]}"><b>{esc(p_[1])}</b></a><span class="sub">{esc(p_[4] or "")}</span>{addbtn(p_, naam)}</td>'
                      f'<td class="p">{tag(eff(p_))}{"<span class=sub>aanbieding</span>" if offer_of(p_) else ""}<span class="sub">{esc(_ut(p_))}</span></td></tr>' for i, p_ in enumerate(rij))
        verschil = (f"Bij <b>{esc(wn)}</b> betaal je nu het minst: {eur(lo)}. Dat is {eur(hi - lo)} ({round(winst)}%) minder dan bij {esc(nm(rij[-1][0]))}." if hi - lo >= .01
                    else f"Overal dezelfde prijs: {eur(lo)}.")
        faq = [(f"Waar is {titel_} het goedkoopst?", f"Vandaag bij {wn}, voor {eur(lo)}. We vergeleken {len(rij)} supermarkten." + (f" Het verschil met de duurste ({nm(rij[-1][0])}) is {eur(hi - lo)}." if hi - lo >= .01 else "")),
               (f"Hoe vaak worden deze prijzen bijgewerkt?", f"Elke dag. Deze pagina is bijgewerkt op {DATUM}; de prijs aan de kassa is leidend.")]
        ch, cld = crumbs(("Merkproducten", "/merkproducten/"), (titel_, None))
        path = f"/product/{sl}/"
        prod_ld = {"@context": "https://schema.org", "@type": "Product", "name": titel_, "url": BASE + path,
                   "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": round(lo, 2), "highPrice": round(hi, 2), "offerCount": len(rij)}}
        _tt = f"{titel_}: prijs vergelijken bij {len(rij)} supermarkten"
        if len(_tt) > 60: _tt = f"{titel_}: prijs bij {len(rij)} supermarkten"  # Google toont ± 60 tekens; de productnaam blijft heel
        # Hier staan geen winkelnamen in de titel, dus 'winkels' i.p.v. 'supermarkten' kost niets: alles max. 60 tekens (was 65; 85 titels van 61-65 tekens, dec 2026).
        if len(_tt) > 60: _tt = f"{titel_}: prijs bij {len(rij)} winkels"
        if len(_tt) > 60: _tt = f"{titel_} prijs vergelijken"
        if len(_tt) > 60: _tt = f"{titel_} prijs"
        _mhtml = page(path, _tt, f"{titel_} is vandaag het goedkoopst bij {wn} ({eur(lo)}). Vergelijk de prijs bij {', '.join(nm(p_[0]) for p_ in rij[:6])}. Elke dag bijgewerkt.",
                           ch + f"<h1>{esc(titel_)}</h1><p class=\"lead\">{verschil}</p>",
                           f'<div class="tblwrap"><table class="ptable"><tbody>{trs}</tbody></table></div>'
                           f'<p class="note">Prijzen van {DATUM}, uit de webwinkels van de supermarkten. Aanbiedingen tellen mee. <a href="/zo-vergelijken-wij/">Zo vergelijken wij</a></p>'
                           + faq_html(faq) + f'<p><a class="cta" rel="nofollow" href="/?q={quote(naam)}">Zet het op je boodschappenlijst</a></p>',
                           [cld, prod_ld, faq_ld(faq)])
        # Search Console (dec 2026): ruim 3.400 pagina's "Gevonden – momenteel niet geïndexeerd" na de komst van 2.378 merkpagina's.
        # Merkproducten bij 3 of 4 supermarkten zijn te dun voor Google: wel voor bezoekers, niet in de sitemap en noindex.
        # Zo gaat Google's crawltijd naar de pagina's met echt veel te vergelijken.
        if len(rij) < MERK_MIN_INDEX:
            _mhtml = _mhtml.replace('<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex,follow">', 1)
            schrijf(path, _mhtml)
        else:
            schrijf(path, _mhtml); made.append((path, "0.4"))
    MERK_N = len(_merklijst)
    # Overzicht per beginletter
    _perl = {}
    for it in _merklijst:
        l_ = slug(it[0])[:1]; l_ = l_ if l_.isalpha() else "0-9"
        _perl.setdefault(l_, []).append(it)
    _letters = sorted(_perl)
    _nav = '<p class="letters">' + " ".join(f'<a href="/merkproducten/{l_}/">{l_.upper()}</a>' for l_ in _letters) + "</p>"
    for l_ in _letters:
        its = sorted(_perl[l_], key=lambda x: x[0].lower())
        ch, cld = crumbs(("Merkproducten", "/merkproducten/"), (l_.upper(), None))
        schrijf(f"/merkproducten/{l_}/", page(f"/merkproducten/{l_}/", f"Merkproducten met de {l_.upper()}: prijzen vergelijken", f"{len(its)} merkproducten met de {l_.upper()}, met per product de goedkoopste supermarkt van vandaag.",
                ch + f"<h1>Merkproducten met de {esc(l_.upper())}</h1>" + _nav,
                '<ul class="links">' + "".join(f'<li><a href="/product/{x[2]}/">{esc(x[0])}</a> <span class="muted">{esc(x[1])} · goedkoopst bij {esc(x[3])} {eur(x[4])}</span></li>' for x in its) + "</ul>", [cld]))
        made.append((f"/merkproducten/{l_}/", "0.3"))
    ch, cld = crumbs(("Merkproducten", None))
    schrijf("/merkproducten/", page("/merkproducten/", f"Merkproducten vergelijken: {MERK_N} producten bij {AANTAL} supermarkten", f"Hetzelfde merkproduct is lang niet overal even duur. Zie voor {MERK_N} merkproducten bij welke supermarkt ze vandaag het goedkoopst zijn.",
            ch + f"<h1>Merkproducten vergelijken</h1><p class=\"lead\">Precies hetzelfde product, zelfde merk en inhoud, bij minstens drie supermarkten naast elkaar. {MERK_N} producten, elke dag bijgewerkt.</p>" + _nav,
            "<h2>Het grootste prijsverschil vandaag</h2><ul class=\"links\">" + "".join(f'<li><a href="/product/{x[2]}/">{esc(x[0])}</a> <span class="muted">{esc(x[1])} · {x[5]} supermarkten · goedkoopst bij {esc(x[3])} {eur(x[4])}</span></li>' for x in sorted(_merklijst, key=lambda x: -x[5])[:60]) + "</ul>", [cld]))
    made.append(("/merkproducten/", "0.6"))
    print("merkproducten:", MERK_N, "pagina's")
except Exception as e:
    import traceback; traceback.print_exc(); print("merkproducten overgeslagen:", e)

# ---------- Pers: kant-en-klaar persbericht met de cijfers van nu, media en contact ----------
try:
    _g = globals()
    _pk = [x for x in (PAK or []) if x.get("tot")]
    _pb = []
    if len(_pk) >= 2:
        _lo, _hi = _pk[0], _pk[-1]; _sch = (1 - _lo["tot"] / _hi["tot"]) * 100
        _pb.append(f"Wie zijn boodschappen bij {nm(_lo['si'])} doet, is het goedkoopst uit: {len(PAKTERMEN)} vaste basisboodschappen kosten daar {eur(_lo['tot'])}, tegen {eur(_hi['tot'])} bij {nm(_hi['si'])}. Dat is {round(_sch)}% verschil voor precies dezelfde boodschappen.")
    _pi = _g.get("PI_STAND")
    if _pi:
        _pb.append(f"Een vast mandje van {_pi['n']} basisboodschappen kost nu gemiddeld {eur(_pi['laatst'])}" + (f", {pct_nl(_pi['verschil'])} ten opzichte van {_pi['sinds']}" if _pi.get("verschil") is not None else "") + ".")
    _kop = f"Goedkoopste supermarkt van {MAAND}: {nm(_pk[0]['si'])}" if _pk else f"Boodschappenprijzen {MAAND}"
    _tekst = (f"<p><b>{esc(_kop)}</b></p><p>Rijssen, {DATUM} – " + " ".join(esc(x) for x in _pb)
              + f" Dat blijkt uit de dagelijkse prijsvergelijking van boodschappenvergelijk.nl, die de prijzen van {AANTAL} supermarkten per kilo, liter of stuk vergelijkt.</p>"
              "<p>De gratis site is gemaakt door Erik Beltman uit Rijssen. Supermarkten kunnen geen plek in de vergelijking kopen; de goedkoopste staat altijd bovenaan.</p>")
    _body = ('<h2>Persbericht met de cijfers van vandaag</h2><div style="border:1px solid #cfdccf;border-radius:12px;padding:4px 16px;background:#fff">' + _tekst + '</div>'
             '<p class="note">Deze tekst wordt elke dag opnieuw berekend. Cijfers en tekst mogen vrij worden overgenomen, met bronvermelding (boodschappenvergelijk.nl) en een link.</p>'
             '<h2>Meer cijfers</h2><ul class="links"><li><a href="/prijsindex/">Prijsindex: worden boodschappen duurder?</a> (met tabel per product per maand)</li>'
             '<li><a href="/prijsrapport/">Prijsrapport: wat werd de afgelopen 30 dagen duurder en goedkoper</a></li><li><a href="/goedkoopste-supermarkt/">Goedkoopste supermarkt van vandaag</a></li>'
             '<li><a href="/goedkoopste-supermarkt-in/">Goedkoopste supermarkt per stad</a></li><li><a href="/zo-vergelijken-wij/">Zo vergelijken wij</a></li></ul>'
             f'<h2>In de media</h2><ul class="links"><li><a href="/in-de-media/">Alle media-aandacht</a></li><li><a href="{HVN_URL}" target="_blank" rel="noopener">Hart van Nederland (SBS6), 16 november 2026</a></li><li><a href="{OOST_URL}" target="_blank" rel="noopener">RTV Oost, 16 november 2026</a></li></ul>'
             '<h2>Contact voor de pers</h2><p>Erik Beltman, maker van boodschappenvergelijk.nl: <a href="mailto:info@boodschappenvergelijk.nl">info@boodschappenvergelijk.nl</a>. Graag beschikbaar voor een interview; schermafbeeldingen op aanvraag.</p>')
    ch, cld = crumbs(("Pers", None))
    schrijf("/pers/", page("/pers/", f"Pers: cijfers over boodschappenprijzen {MAAND}", f"Persinformatie van boodschappenvergelijk.nl: een kant-en-klaar persbericht met de cijfers van vandaag, de prijsindex, media en contact.",
            ch + f'<h1>Pers</h1><p class="lead">Cijfers over boodschappenprijzen bij {AANTAL} supermarkten, elke dag bijgewerkt. Vrij te gebruiken met bronvermelding.</p>', _body,
            [cld, {"@context": "https://schema.org", "@type": "WebPage", "name": "Pers", "url": BASE + "/pers/"}]))
    made.append(("/pers/", "0.5"))
except Exception as e:
    print("pers niet gemaakt:", e)

# ---------- llms.txt voor AI-zoekmachines: altijd actuele aantallen en de goedkoopste ----------
try:
    _ll = open(os.path.join(ROOT, "site", "llms.txt"), encoding="utf-8").read()
    _ll = (_ll.replace("{{AANTAL}}", str(AANTAL)).replace("{{WINKELS}}", ", ".join([NAMEN.get(x, x) for x in ACTIEF] + [NAMEN.get(x, x) + " (alleen aanbiedingen)" for x in sorted({o_["s"] for o_ in NU_GELDIG if o_.get("s") in NAMEN} - set(ACTIEF))])).replace("{{DATUM}}", DATUM)
              .replace("{{GOEDKOOPST}}", f"{nm(PAK[0]['si'])} ({eur(PAK[0]['tot'])} voor {len(PAKTERMEN)} vaste boodschappen, {DATUM})" if PAK else "zie de ranglijst"))
    open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write(_ll)
except Exception as e:
    print("llms.txt niet bijgewerkt:", e)

# ---------- 404, sitemap, robots ----------
schrijf("/404.html", page("/404.html", "Pagina niet gevonden | Boodschappenvergelijk", "Deze pagina bestaat niet (meer).", "<script>(window.goatcounter=window.goatcounter||{}).path=\"404\"+location.pathname</script><h1>Deze pagina bestaat niet</h1><p class=\"lead\">Misschien is het product verplaatst. Zoek het gewoon opnieuw.</p>",
    '<form action="/" class="tools" style="max-width:520px"><label><span class="sr">Zoek een product</span><input type="search" name="q" placeholder="Bijvoorbeeld pindakaas"></label></form><a class="cta" href="/">Naar de startpagina</a>'))
_beeld = lambda p: "".join(f"<image:image><image:loc>{u}</image:loc></image:image>" for u in MAAL_BEELDEN.get(p, []))
# Eerlijke lastmod: alleen een nieuwe datum als de inhoud van de pagina echt veranderd is (prijzen, acties, tekst).
# Google negeert lastmod als die altijd 'vandaag' is. De vingerafdrukken van de vorige build halen we van de live site.
import hashlib, urllib.request
try:
    _oud = json.loads(urllib.request.urlopen(urllib.request.Request(BASE + "/data/paginas.json", headers={"User-Agent": "bouw"}), timeout=20).read())
except Exception as _e:
    print("vorige paginavingerafdrukken niet gevonden:", _e); _oud = {}
_ruis = re.compile("|".join(re.escape(x) for x in {DATUM, VANDAAG, MAAND, VERSIE} if x) + r"|\?v=[^\"'&]+|gb-v\d+-\d+")
_nieuw = {}
for _p, _ in made:
    try:
        _f = os.path.join(OUT, _p.strip("/"), "index.html") if _p.endswith("/") else os.path.join(OUT, _p.lstrip("/"))
        _h = hashlib.sha1(_ruis.sub("", open(_f, encoding="utf-8").read()).encode()).hexdigest()[:16]
    except Exception:
        _h = ""
    _o = _oud.get(_p)
    _nieuw[_p] = [_h, _o[1] if _o and _o[0] == _h and _h else VANDAAG]
json.dump(_nieuw, open(os.path.join(OUT, "data", "paginas.json"), "w"), separators=(",", ":"))
# Vervallen productpagina's: valt een product uit de prijsdata, dan bestond /vergelijk/<product>/ gisteren nog wel
# (Google kent het adres) maar vandaag niet meer -> 404. Stuur zo'n adres door naar het meest lijkende product
# (of de lijst met alle producten). 302, want komt het product terug in de data, dan staat de pagina er weer
# (een bestaand bestand gaat op Netlify altijd voor) en halen we het adres hier uit de lijst.
# De lijst gaat van build naar build mee via de live site (/data/vervallen.json).
try:
    _verv = json.loads(urllib.request.urlopen(urllib.request.Request(BASE + "/data/vervallen.json", headers={"User-Agent": "bouw"}), timeout=20).read())
except Exception as _e:
    print("vorige lijst vervallen pagina's niet gevonden:", _e); _verv = {}
# Al bekend als 404 in Search Console (6 december 2026), voordat deze lijst bestond.
for _p in ("/vergelijk/tonijn-in-blik/", "/vergelijk/garnalenkroket/"): _verv.setdefault(_p, "")
for _p in _oud:
    if _p.startswith("/vergelijk/") and _p.count("/") == 3: _verv.setdefault(_p, "")
_bestaat = lambda p: os.path.exists(os.path.join(OUT, p.strip("/"), "index.html"))
_slugs = [slug(t) for t in PICKED]
def _lijkt(oud):
    s = oud.strip("/").split("/")[-1]; best, bs = "/vergelijk/", 3.9
    for c in _slugs:
        tk = [x for x in c.split("-") if len(x) >= 4]
        if not tk: continue
        sc = sum(len(x) for x in tk if x in s) - 0.5 * sum(len(x) for x in tk if x not in s)
        if sc > bs or (sc == bs and best != "/vergelijk/" and len(c) < len(best)): best, bs = f"/vergelijk/{c}/", sc
    return best
_dubbel = {f"/vergelijk/{slug(a)}/": f"/vergelijk/{slug(b)}/" for a, b in DUBBEL.items()}
_verv = {p: _lijkt(p) for p in _verv if not _bestaat(p) and p not in _dubbel}
# Spellingvarianten (DUBBEL in vergelijk.py) vast en permanent naar de hoofdvorm, vóór de 302's hieronder.
with open(os.path.join(OUT, "_redirects"), "a") as _f:
    _f.write("".join(f"{p} {d} 301\n{p.rstrip('/')} {d} 301\n" for p, d in sorted(_dubbel.items())))
json.dump(_verv, open(os.path.join(OUT, "data", "vervallen.json"), "w"), separators=(",", ":"), ensure_ascii=False)
with open(os.path.join(OUT, "_redirects"), "a") as _f:
    _f.write("".join(f"{p} {d} 302\n{p.rstrip('/')} {d} 302\n" for p, d in sorted(_verv.items())))
print(len(_verv), "vervallen productpagina's doorgestuurd:", ", ".join(f"{p} -> {d}" for p, d in list(sorted(_verv.items()))[:5]))
print(sum(1 for v in _nieuw.values() if v[1] == VANDAAG), "van", len(_nieuw), "pagina's veranderd")
open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' +
    "".join(f"  <url><loc>{BASE}{p}</loc><lastmod>{_nieuw[p][1]}</lastmod>{_beeld(p)}</url>\n" for p, pr in made) + "</urlset>\n")
_ai_train = ["GPTBot", "CCBot", "Google-Extended", "Applebot-Extended", "anthropic-ai", "ClaudeBot", "meta-externalagent", "Meta-ExternalAgent", "Bytespider", "Amazonbot", "cohere-ai", "cohere-training-data-crawler", "Diffbot", "ImagesiftBot", "Omgilibot", "PetalBot", "Timpibot", "AI2Bot", "img2dataset"]
open(os.path.join(OUT, "robots.txt"), "w").write("# Inhoud beschermd door auteursrecht en databankenrecht: zie " + BASE + "/gebruiksvoorwaarden/\n# AI-zoekmachines (zoals ChatGPT-zoeken, Perplexity en Claude) mogen de site wel bezoeken, zodat mensen haar daar vinden.\n# Crawlers die inhoud verzamelen om AI-modellen mee te trainen niet.\n\n" + "".join(f"User-agent: {b}\n" for b in _ai_train) + "Disallow: /\n\nUser-agent: *\nAllow: /\n# Ruwe prijsbestanden zijn voor de app zelf, niet om over te nemen (databankenrecht).\nDisallow: /producten.json\nDisallow: /producten-kern.json\nDisallow: /producten-rest.json\nDisallow: /winkels.json\nDisallow: /p/\nDisallow: /data/\nDisallow: /api/\n# Zoek- en scanlinks (/?q=pindakaas) tonen de startpagina: geen eigen pagina's, dus niet laten crawlen.\n# Zo gaat Google's crawltijd naar de echte product- en categoriepagina's.\nDisallow: /*?q=\nDisallow: /*?v=\nDisallow: /*?scan=\n\nSitemap: " + BASE + "/sitemap.xml\n")
print(len(made), "pagina's in de sitemap")
