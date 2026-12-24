# Weekbudget-planner: /weekbudget/. Wordt vanuit bouw_paginas.py uitgevoerd (exec), na de maaltijden en het weekpakket.
# Schrijft per ingrediënt en winkel de verpakkingen die ooit de voordeligste zijn; scripts/weekbudget.js rekent daarmee in de browser.
import subprocess as _sp, tempfile as _tf
_wb_path = "/weekbudget/"
def _wb_pakken(per_q):
    """per_q: lijst van {si: product}. Geeft per winkel de verschillende verpakkingen."""
    uit = {}
    for d in per_q:
        for si, p in d.items(): uit.setdefault(si, {})[plink(p) + "|" + p[1]] = p
    return uit
def _wb_pak(p, stuk, kg_per_st=True):
    v, u = MK.eenheidsprijs(p)
    if not v: return None
    inhoud = eff(p) / v
    if u == "st" and kg_per_st:
        if not stuk: return None
        inhoud *= stuk
    o = offer_of(p); sn = stuks_nodig(o) if o else 0
    los = round(stuk or .1, 3) if kg_per_st and u == "kg" and "los" in p[7] else 0
    return [round(eff(p), 2), round(inhoud, 4), p[1], p[4] or "", plink(p), los, round(p[3], 2) if sn else 0, sn]
import maaltijd_kosten as MK
_wb_w = [si for si, s_ in enumerate(stores) if s_.get("count") and s_["id"] not in BIO_WINKELS and s_["id"] != "lidl"]  # Lidl: geen actuele gewone prijzen
_wb_i, _wb_idx, _wb_m = [], {}, []
_wb_q = collections.defaultdict(set)
_wb_actief = lambda m: [r for r in m["ing"] if (r[3] if len(r) > 3 else "") not in ("v", "o")]
for m in MAAL:
    for r in _wb_actief(m): _wb_q[r[0]].add(r[1] / m.get("porties", 4))
# Ontbijt en lunch per persoon per week (kg of liter), zoals op /boodschappen-per-week/ maar zonder koffie. Zelfde sleutels als de recepten,
# zodat een pak melk of boter dat al voor een gerecht nodig is, ook voor het ontbijt meetelt.
MK.I.setdefault("bananen", (["bananen"], 90, .16, ["chips", "gedroogd", "sap", "drink", "smoothie", "bak", "baby", "yoghurt"]))
WB_ONTBIJT = [("_brood", 1.5, "Volkorenbrood"), ("halfvolle melk", 2, "Halfvolle melk"), ("yoghurt", 1, "Yoghurt"), ("_kaas", .15, "Kaas in plakken"), ("pindakaas", .1, "Pindakaas"),
              ("roomboter", .1, "Roomboter"), ("eieren", .24, "Eieren"), ("_appels", 1, "Appels"), ("bananen", .7, "Bananen")]
# Brood (in hele broden), kaasplakken en appels heten bij elke winkel anders: hier op naam kiezen.
def _wb_eigen(soort):
    uit = {}
    for p in prods:
        if p[0] not in _wb_w or not p[3]: continue
        n = (p[1] + " " + (p[4] or "")).lower(); v, u = MK.eenheidsprijs(p); kg = eff(p) / v if v and u == "kg" else None
        if soort == "_brood":
            if not re.search(r"volkoren", n) or not re.search(r"\b(heel|half)\b", n) or re.search(r"meel|cracker|broodjes|bollen|koolhydraat|rozijn|noten|roggebrood|glutenvrij|naan|spelt|beschuit|toast", n): continue
            inh = .5 if re.search(r"\bhalf\b", n) else 1
        elif soort == "_kaas":
            if not kg or not .14 <= kg <= .6 or not re.search(r"plak", n) or not re.search(r"\b(jong|jonge|belegen)\b", n) or re.search(r"geit|vegan|rook|smelt|komijn|ham|kip|light", n): continue
            inh = kg
        else:
            if not kg or not .6 <= kg <= 3 or not 1 <= v <= 4 or not re.search(r"\b(elstar|jonagold|appels|handappels)\b", n) or re.search(r"rode ?kool|moes|sap|stroop|gedroogd|sinaas|granaat|partjes|taart|aard|drank|ml\b|olvarit|baby|kids|schijf", n): continue
            inh = kg
        o = offer_of(p); sn = stuks_nodig(o) if o else 0
        uit.setdefault(p[0], []).append([round(eff(p), 2), round(inh, 4), p[1], p[4] or "", plink(p), .15 if soort == "_appels" and "los" in p[7] else 0, round(p[3], 2) if sn else 0, sn])
    return {si: list({x[4] + x[2]: x for x in sorted(l, key=lambda x: x[0] / x[1])[:3] + sorted(l, key=lambda x: x[0])[:2]}.values()) for si, l in uit.items()}
for k, q, _ in WB_ONTBIJT:
    if k[0] != "_": _wb_q[k].add(q)
for k, qs in _wb_q.items():
    # hoeveelheden van 1 portie tot een groot gezin met het ingrediënt in meer gerechten
    lo_, hi_ = min(qs), max(qs) * 24; proef, x = [], lo_
    while x < hi_: proef.append(x); x *= 1.6
    per = _wb_pakken([{si: r[1] for si, r in _ingprijs(k, q).items()} for q in proef])
    _wb_idx[k] = len(_wb_i)
    rij = []
    for si in _wb_w:
        ps = [x_ for x_ in (_wb_pak(p, MK.I[k][2]) for p in per.get(si, {}).values()) if x_]
        rij.append(ps or 0)
    _wb_i.append([None, rij])
for m in MAAL:
    s_ = 1 / m.get("porties", 4); ing = {}
    for r in _wb_actief(m):
        i = _wb_idx[r[0]]; ing[i] = round(ing.get(i, 0) + r[1] * s_, 5)
        if not _wb_i[i][0]: _wb_i[i][0] = cap(r[2].split(" (")[0])
    f_ = 0
    if m["slug"] in FOTO: f_ = 2 if os.path.exists(os.path.join(ROOT, "site", "maaltijden-foto", m["slug"] + "-kaart-s.webp")) else 1
    _wb_m.append({"s": m["slug"], "n": m["naam"], "t": m["soort"], "tijd": m["tijd"], "k": m["kcal"], "d": m.get("dier", []), "f": f_,
                  "l": [c for c, v in (("gv", "glutenvrij"), ("vg", "vegan"), ("lv", "lactosevrij"), ("hl", "halal"), ("ks", "koosjer"), ("ew", "eiwitrijk")) if m.get(v)], "i": sorted(ing.items())})
for k, _, n in WB_ONTBIJT:
    if k[0] == "_":
        e_ = _wb_eigen(k); _wb_idx[k] = len(_wb_i); _wb_i.append([n, [e_.get(si) or 0 for si in _wb_w]])
_wb_o = [(_wb_idx[k], q) for k, q, _ in WB_ONTBIJT]
for k, _, n in WB_ONTBIJT:
    _wb_i[_wb_idx[k]][0] = n
# Winkels waar we voor te weinig recepten alle ingrediënten online vinden (Lidl, Vomar, Poiesz) doen niet mee.
_wb_ok = [j for j in range(len(_wb_w)) if sum(all(_wb_i[i][1][j] for i, _ in m["i"]) for m in _wb_m) >= 40]
_wb_w = [_wb_w[j] for j in _wb_ok]
for x_ in _wb_i: x_[1] = [x_[1][j] for j in _wb_ok]
_wb_data = {"w": [stores[si]["id"] for si in _wb_w], "n": [nm(si) for si in _wb_w], "i": _wb_i, "m": _wb_m, "o": _wb_o}
os.makedirs(os.path.join(OUT, "weekbudget"), exist_ok=True)
_wb_json = os.path.join(OUT, "data", "weekbudget.json")
json.dump(_wb_data, open(_wb_json, "w"), ensure_ascii=False, separators=(",", ":"))
_wb_src = open(os.path.join(ROOT, "scripts", "weekbudget.js")).read()
open(os.path.join(OUT, "weekbudget", "planner.js"), "w").write(_wb_src)
# Voorbeeldtabel: het voordeligste menu per huishouden, met dezelfde rekenregels als de planner.
_wb_vb = []
try:
    _wb_n = r'''const fs=require("fs"),WB=new Function(fs.readFileSync(process.argv[1],"utf8")+";return WB")(),D=JSON.parse(fs.readFileSync(process.argv[2]));const uit=[];
for(const ontbijt of [false,true])for(const p of [1,2,3,4,5]){let b=null;for(let s=1;s<=4;s++){let x=s*7919;const rnd=()=>(x=(x*48271)%2147483647)/2147483647;
const r=WB.plan(D,{budget:0,dagen:7,porties:p,ontbijt,winkels:D.w.map((_,i)=>i),mag:()=>true,rnd});if(!r.fout&&(!b||r.t<b.t))b=r}
if(b)uit.push([p,ontbijt,b.t,b.w,b.ms.map(m=>m.s)])}console.log(JSON.stringify(uit))'''
    _wb_vb = json.loads(_sp.run(["node", "-e", _wb_n, os.path.join(ROOT, "scripts", "weekbudget.js"), _wb_json], capture_output=True, text=True, timeout=240, check=True).stdout)
except Exception as _e: print("LET OP: weekbudget-voorbeelden niet berekend:", _e, getattr(_e, "stderr", "")[:300])
_wb_t = {(p, o_): (t, w) for p, o_, t, w, _ in _wb_vb}
_wb_heeft = all((p, o_) in _wb_t for p in range(1, 6) for o_ in (False, True))
if _wb_heeft:
    _p = lambda n: f'{n} {"persoon" if n == 1 else "personen"}'
    _wb_tab = ('<h2>Hoe laag kan je weekbudget zijn?</h2><p>Het voordeligste menu dat de planner vond, met de prijzen van vandaag. Alles als hele verpakkingen bij één supermarkt.</p><div class="tblwrap"><table class="ptable"><thead><tr><th>Huishouden</th><th style="text-align:right">7 avondmaaltijden</th><th style="text-align:right">Plus ontbijt en lunch</th></tr></thead><tbody>'
        + "".join(f'<tr><td><b>{_p(n)}</b></td>' + "".join(f'<td class="p">{eur(_wb_t[n, o_][0])}<span class="sub">{esc(_wb_data["n"][_wb_t[n, o_][1]])}</span></td>' for o_ in (False, True)) + '</tr>' for n in range(1, 6))
        + f'</tbody></table></div><p class="note">Bijgewerkt op {DATUM}, inclusief lopende aanbiedingen. Drinken, koffie, snacks, voorraadkastspullen en verzorging tellen niet mee.</p>')
    _wb_f1 = f"Dat hangt af van je huishouden. Met de prijzen van {DATUM} kosten 7 avondmaaltijden voor 2 personen minimaal ongeveer {eur(_wb_t[2, False][0])} en voor 4 personen {eur(_wb_t[4, False][0])}. Met ontbijt en lunch erbij is dat {eur(_wb_t[2, True][0])} en {eur(_wb_t[4, True][0])}."
else: _wb_tab, _wb_f1 = "", "Dat hangt af van je huishouden. Vul in de planner je budget en het aantal personen in; je ziet meteen of het past."
_wb_faq = [("Hoeveel weekbudget heb je nodig voor boodschappen?", _wb_f1),
    ("Hoe maakt de planner een weekmenu binnen mijn budget?", f"De planner kiest uit {len(_wb_m)} recepten een gevarieerd menu, telt alle ingrediënten bij elkaar op en rekent per supermarkt uit wat de hele verpakkingen kosten. Past het niet, dan ruilt hij gerechten tot het wel past."),
    ("Zijn het echte prijzen?", "Ja. We rekenen met de prijzen en aanbiedingen uit de webwinkels van de supermarkten, elke dag bijgewerkt. Geldt een actie pas bij meer stuks en heb je er minder nodig, dan rekenen we de gewone prijs. De prijs aan de kassa is leidend."),
    ("Kan ik een gerecht vervangen dat ik niet lekker vind?", "Ja. Tik bij het gerecht op Ander. Je krijgt dan een ander gerecht dat ook binnen je budget past."),
    ("Waarom staat mijn supermarkt er niet bij?", f"De planner rekent met {', '.join(nm(si) for si in _wb_w[:-1])} en {nm(_wb_w[-1])}. Van andere supermarkten, zoals Lidl en Vomar, vinden we online te weinig prijzen om een compleet weekmenu te maken."),
    ("Kan ik kiezen wat voor gerechten ik krijg?", "Ja. Kies gevogelte, rundvlees, varkensvlees, vis of vegetarisch, en het soort gerecht: pasta, rijst, aardappel, ovenschotel, wereldkeuken, soep of salade. Je kunt ook filteren op caloriearm, halal, koosjer, vegan, glutenvrij en lactosevrij. Halal en koosjer betekent hier zonder verboden ingrediënten; kies zelf vlees met het juiste keurmerk."),
    ("Hoe tellen kinderen mee?", "Een kind telt voor ongeveer twee derde van een portie voor een volwassene. Eten je kinderen net zoveel als jij, tel ze dan als volwassenen."),
    ("Kan ik aangeven wat ik al in huis heb?", "Ja. Open de boodschappenlijst onder je menu en vink aan wat je al hebt. Dat telt dan niet mee in het totaal en komt niet op je lijst. Tik daarna op Ander menu en je krijgt vaker gerechten met wat je al in huis hebt. Producten uit Mijn voorraad thuis worden vanzelf herkend als de naam hetzelfde is."),
    ("Kost de planner geld?", "Nee. Hij is gratis en je hebt geen account nodig. Je keuzes blijven in je eigen browser.")]
def _wb_st(x, lbl, sub=""):
    return (f'<div class="wbrij"><span>{lbl}{f"<small>{sub}</small>" if sub else ""}</span><span class="wbst"><button type="button" data-st="{x}-" aria-label="{lbl}: minder">−</button><output id="wb{x}" aria-live="polite">{dict(v=2, k=0, d=7)[x]}</output><button type="button" data-st="{x}+" aria-label="{lbl}: meer">+</button></span></div>')
WB_KEUZES = [("Vlees, vis of vegetarisch", (("kip", "🍗 Gevogelte"), ("rund", "🥩 Rundvlees"), ("varken", "🥓 Varkensvlees"), ("vis", "🐟 Vis"), ("vega", "🥕 Vegetarisch"))),
    ("Soort gerecht", (("pasta", "🍝 Pasta"), ("rijst", "🍛 Rijst en noedels"), ("aardappel", "🥔 Aardappel"), ("oven", "🥘 Ovenschotel"), ("wereld", "🌍 Wereldkeuken"), ("soep", "🍲 Soep"), ("salade", "🥗 Salade"))),
    ("Dieet en wensen", (("arm", "Caloriearm"), ("eiwit", "💪 Eiwitrijk"), ("halal", "Halal"), ("koosjer", "Koosjer"), ("vegan", "🌱 Vegan"), ("gv", "🌾 Glutenvrij"), ("lv", "🥛 Lactosevrij"), ("snel", "⏱️ Tot 30 min"), ("geenvarken", "Geen varkensvlees"), ("geenvis", "Geen vis")))]
_wb_css = """.wbkaart{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:18px;box-shadow:0 6px 24px rgba(14,60,36,.08)}
.wbkaart label.wbv{font-weight:700;font-size:18px}.wbbed{font:800 58px/1 var(--num);color:var(--green);margin:6px 0 2px}.wbbed small{font-size:30px;margin-right:4px}
.wbkaart input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:32px;background:none;margin:0;cursor:pointer}
.wbkaart input[type=range]::-webkit-slider-runnable-track{height:10px;border-radius:9px;background:linear-gradient(90deg,var(--green) var(--p,35%),var(--line) var(--p,35%))}
.wbkaart input[type=range]::-moz-range-track{height:10px;border-radius:9px;background:var(--line)}.wbkaart input[type=range]::-moz-range-progress{height:10px;border-radius:9px;background:var(--green)}
.wbkaart input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:30px;height:30px;margin-top:-10px;border-radius:50%;background:#fff;border:4px solid var(--green);box-shadow:0 1px 5px rgba(0,0,0,.25)}
.wbkaart input[type=range]::-moz-range-thumb{width:24px;height:24px;border-radius:50%;background:#fff;border:4px solid var(--green)}
.wbuitersten{display:flex;justify-content:space-between;font-size:14px;color:var(--muted)}.wbrij{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:9px 0;border-top:1px solid var(--line);font-weight:700}
.wbrij small{display:block;font-weight:400;color:var(--muted);font-size:13px}.wbst{display:flex;align-items:center;gap:4px;flex:none}.wbst output{min-width:32px;text-align:center;font:800 24px/1 var(--num)}
.wbst button{width:44px;height:44px;border-radius:50%;border:2px solid var(--line);background:var(--surface);color:var(--green);font-size:24px;line-height:1;font-weight:700;padding:0;cursor:pointer}.wbst button:disabled{opacity:.35;cursor:default}
.wbrij input[type=checkbox]{width:26px;height:26px;accent-color:var(--green);flex:none}.wbkaart details{border-top:1px solid var(--line);padding:12px 0}.wbkaart summary{font-weight:700;cursor:pointer}
.wbkeus{border-top:1px solid var(--line);padding:12px 0 4px}.wbkk{font-weight:700;font-size:18px;margin:0;display:flex;justify-content:space-between;align-items:center;min-height:32px}.wbkk button{background:none;border:0;color:var(--green);font:inherit;font-size:15px;text-decoration:underline;padding:6px;cursor:pointer}.wbgr{margin:10px 0 0;font-size:14px;color:var(--muted);font-weight:700}.wbkeus .chips{flex-wrap:wrap;margin:6px 0;overflow:visible;gap:7px}html body .wbkeus .chip{min-height:38px}.wbkeus .note{margin:8px 0}.wbkaart select{width:100%;min-height:44px;font:inherit;border:2px solid var(--line);border-radius:10px;background:var(--surface);color:var(--ink);padding:6px 10px;margin-top:4px}
.wbkaart .wbgo{width:100%;margin-top:6px;font-size:18px;padding:14px}.wbgo,.wbop{background:var(--green);color:var(--on-green);border:0;border-radius:12px;font-weight:700;cursor:pointer}.wbop{padding:12px 16px;font-size:16px}.wbnw{padding:11px 14px;margin-top:8px}
#wbuit{scroll-margin-top:12px;margin-top:18px;min-height:480px}.wbsom{background:var(--green-soft);border:2px solid var(--green);border-radius:18px;padding:16px 18px}.wbsom.wbte{background:var(--deal-soft);border-color:var(--deal)}
.wbsom p{margin:0 0 8px}.wbkop{font-weight:700}.wbtot{font-size:20px}.wbtot b:first-child{font:800 42px/1 var(--num)}
.wbmenu{list-style:none;padding:0;margin:10px 0}.wbmenu li{display:flex;align-items:center;gap:12px;padding:8px 0;border-bottom:1px solid var(--line)}.wbmenu img,.wbg{width:84px;height:63px;object-fit:cover;border-radius:10px;flex:none;background:var(--green-soft);display:grid;place-items:center;font-size:28px}
.wbmenu li>div{flex:1;min-width:0}.wbmenu a{font-weight:700;color:var(--ink);text-decoration:none;display:block;line-height:1.25}.wbmenu .sub{display:block;font-size:14px;color:var(--muted)}.wban{flex:none;min-height:44px;padding:8px 10px;font-size:14px}
.wbbalk{height:12px;border-radius:9px;background:rgba(14,60,36,.16);overflow:hidden;margin:0 0 10px}.wbbalk i{display:block;height:100%;border-radius:9px;background:var(--green)}.wbte .wbbalk i{background:var(--deal)}
.wbruil{display:flex;align-items:center;gap:10px;justify-content:space-between;margin:12px 0 0!important;padding-top:12px;border-top:1px solid var(--line);font-size:15px}.wbruil button{flex:none;min-height:44px;padding:8px 16px}
#wbuit .ptable td.p{white-space:nowrap}#wbthw{background:none;border:0;padding:6px;font:inherit;color:var(--green);text-decoration:underline;cursor:pointer}.wbck{width:44px;padding-right:0!important}.wbck input{width:26px;height:26px;margin:0;accent-color:var(--green);display:block}.wbth td{opacity:.6}.wbth .wbck{opacity:1}.wbmeer .wbgr:first-of-type{margin-top:14px}
@media(min-width:900px){.wbkaart{max-width:640px}}
main{position:relative;isolation:isolate}
main::before{content:"";position:absolute;z-index:-1;inset:0 0 auto;height:860px;background:linear-gradient(rgba(20,10,5,.62),rgba(20,10,5,.38) 260px,rgba(20,10,5,.12) 60%,transparent 70%),url(/maaltijden-foto/weekbudget-achtergrond.webp) center 30%/cover;-webkit-mask-image:linear-gradient(#000 78%,transparent);mask-image:linear-gradient(#000 78%,transparent)}
.pagehead h1,.pagehead .lead{color:#fff;text-shadow:0 1px 10px rgba(0,0,0,.65)}
.pagehead .crumbs,.pagehead .crumbs a,.pagehead [aria-label=Kruimelpad],.pagehead [aria-label=Kruimelpad] a{color:#fff;text-shadow:0 1px 6px rgba(0,0,0,.7)}
.wbkaart{box-shadow:0 10px 34px rgba(0,0,0,.28)}"""
ch, cld = crumbs(("Complete maaltijden", "/maaltijden/"), ("Weekbudget", None))
_wb_head = ch + f'<h1>Weekmenu binnen je budget</h1><p class="lead">Kies wat je per week wilt uitgeven. Je krijgt een weekmenu met boodschappenlijst, met de echte prijzen bij {len(_wb_w)} supermarkten.</p>'
_wb_body = (f'<form class="wbkaart" id="wbform" data-src="/data/weekbudget.json?v={quote(VERSIE)}"><label class="wbv" for="wbb">Wat is je budget per week?</label>'
    '<p class="wbbed"><small>€</small><span id="wbbt">100</span></p><input type="range" id="wbb" min="20" max="250" step="5" value="100"><div class="wbuitersten"><span>€ 20</span><span id="wbpp"></span><span>€ 250</span></div>'
    + _wb_st("v", "Volwassenen") + _wb_st("k", "Kinderen", "tot 12 jaar") + _wb_st("d", "Avondmaaltijden", "per week")
    + '<label class="wbrij"><span>Ook ontbijt en lunch<small>brood, beleg, zuivel, eieren en fruit</small></span><input type="checkbox" id="wbo"></label>'
    '<div class="wbkeus"><p class="wbkk">Waar heb je zin in? <button type="button" id="wbwis" hidden>Wis keuze</button></p>'
    + "".join(('<details class="wbmeer" id="wbmeer"><summary>Soort gerecht en dieet<span id="wbmn"></span></summary>' if i_ == 1 else "") + f'<p class="wbgr" id="wbg{i_}">{t_}</p><div class="chips" role="group" aria-labelledby="wbg{i_}">' + "".join(f'<button type="button" class="chip" data-f="{k}" aria-pressed="false">{t}</button>' for k, t in l_) + "</div>" for i_, (t_, l_) in enumerate(WB_KEUZES))
    + '</details><p class="note" id="wbtel" role="status"></p></div><details><summary>Supermarkt kiezen<span id="wbfn"></span></summary>'
    + '<label for="wbw">Supermarkt</label><select id="wbw"><option value="">De goedkoopste voor mij</option>' + "".join(f'<option value="{stores[si]["id"]}">{esc(nm(si))}</option>' for si in _wb_w) + '</select></details>'
    '<button type="submit" class="wbgo">Maak mijn weekmenu</button></form><div id="wbuit" aria-label="Je weekmenu"><p class="note">Je weekmenu wordt gemaakt…</p><noscript>Zet JavaScript aan om de planner te gebruiken, of bekijk het <a href="/maaltijden/weekmenu/">goedkope weekmenu</a>.</noscript></div>'
    + _wb_tab + '<h2>Zo werkt het</h2><ol><li>Schuif naar het bedrag dat je per week wilt uitgeven.</li><li>Kies met hoeveel mensen je eet en voor hoeveel dagen.</li><li>Je krijgt een menu dat binnen je budget past. Vind je iets niet lekker, tik dan op Ander.</li><li>Zet alles in één tik op je boodschappenlijst.</li></ol>'
    '<h2>Meer hulp bij een klein budget</h2><ul class="links"><li><a href="/maaltijden/weekmenu/">Goedkoop weekmenu van deze week</a></li><li><a href="/eten-voor-50-euro-per-week/">Eten voor 50 euro per week</a></li><li><a href="/boodschappen-per-week/">Wat kosten boodschappen per week?</a></li><li><a href="/maaltijden/goedkoop-avondeten/">De 10 goedkoopste maaltijden</a></li><li><a href="/besparen/">Besparen op boodschappen</a></li></ul>'
    + faq_html(_wb_faq) + f'<script src="/weekbudget/planner.js?v={quote(VERSIE)}" defer></script>')
_wb_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Weekbudget-planner – Boodschappenvergelijk", "url": BASE + _wb_path, "applicationCategory": "LifestyleApplication",
    "operatingSystem": "Alle (werkt in de browser)", "inLanguage": "nl-NL", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
    "featureList": ["Weekmenu binnen een zelfgekozen weekbudget", f"Prijzen van {len(_wb_w)} supermarkten", "Boodschappenlijst met hele verpakkingen", "Kiezen uit gevogelte, rundvlees, varkensvlees, vis en vegetarisch", "Kiezen uit pasta, rijst, aardappel, ovenschotel, soep en salade", "Filters voor caloriearm, halal, koosjer, vegan, glutenvrij en lactosevrij", "Aanvinken wat je al in huis hebt", "Goedkopere ruil per gerecht", "Geen account nodig"],
    "publisher": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/"}, "author": {"@type": "Person", "name": "Erik Beltman"}, "datePublished": "2026-12-23", "dateModified": VANDAAG}
# De achtergrondfoto is het grootste element (LCP); vooraf laden scheelt Lighthouse ~0,7 s wachttijd (dec 2026).
WB_FOTO_PRELOAD = '<link rel="preload" href="/maaltijden-foto/weekbudget-achtergrond.webp" as="image" type="image/webp" fetchpriority="high">'
schrijf(_wb_path, page(_wb_path, "Weekmenu binnen je budget maken, met boodschappenlijst", f"Vul je weekbudget in en krijg een weekmenu met boodschappenlijst dat erbinnen past. Echte prijzen van {len(_wb_w)} supermarkten. Gratis, zonder account.",
    _wb_head, _wb_body, [cld, _wb_app, faq_ld(_wb_faq)], actief="/maaltijden/", extra_css=_wb_css, og_title="Weekmenu binnen je budget").replace("</head>", WB_FOTO_PRELOAD + "</head>", 1))
made.append((_wb_path, "0.9"))
print("/weekbudget/:", len(_wb_m), "maaltijden,", len(_wb_i), "ingrediënten,", os.path.getsize(_wb_json) // 1024, "kB;", _wb_vb and [(x[0], x[1], round(x[2], 2), _wb_data["w"][x[3]]) for x in _wb_vb])
for i, q in _wb_o: print("  ontbijt:", _wb_i[i][0], {_wb_data["w"][j]: min(WB_, key=lambda z: z[0])[:3] for j, x in enumerate(_wb_i[i][1]) if x for WB_ in [x]}, "ontbreekt:", [_wb_data["w"][j] for j, x in enumerate(_wb_i[i][1]) if not x])
