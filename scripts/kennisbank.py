# Kennisbank: korte, duidelijke uitlegartikelen over slim boodschappen doen.
# Wordt vanuit bouw_paginas.py uitgevoerd (exec), dus page(), crumbs(), schrijf() enz. zijn beschikbaar.
_g = globals()
_huis_pct = round(statistics.median(v[3] for v in _g["_huis_vb"]) * 100) if _g.get("_huis_vb") else 30
_pp_week = eur(bedrag(1, lo[1])) if all(k in _g for k in ("bedrag", "lo")) else None

def _l(href, tekst): return f'<a href="{href}">{tekst}</a>'

# Artikelen met eigen, actuele prijzen: per soort de goedkoopste en duurste supermarkt (prijs per kilo, liter of stuk).
import collections
_EH = {"kg": "kilo", "l": "liter", "st": "stuk"}
def _soort(termen):
    rijen, eerste = [], None
    for t, label in termen:
        try: ps = [(si, p) for si, p in per_store(matches(t), t).items() if eff_unit(p) and stores[si]["id"] not in BIO_WINKELS]
        except Exception: ps = []
        eh = collections.Counter(p[6] for _, p in ps).most_common(1)[0][0] if ps else None
        ps = sorted([(si, p) for si, p in ps if p[6] == eh], key=lambda x: eff_unit(x[1]))
        if len(ps) < 3: continue
        (lo_s, lo_p), (hi_s, hi_p) = ps[0], ps[-1]
        r = (label, t, nm(lo_s), lo_p, nm(hi_s), hi_p, _EH.get(eh, eh), len(ps))
        rijen.append(r); eerste = eerste or r
    if not rijen: return "", None
    href = lambda t: f"/vergelijk/{slug(t)}/"
    tab = ('<div class="tblwrap"><table class="ptable"><thead><tr><th>Soort</th><th>Goedkoopst</th><th style="text-align:right">Per eenheid</th><th>Duurst</th><th style="text-align:right">Per eenheid</th></tr></thead><tbody>'
           + "".join(f'<tr><td>{(chr(60) + "a href=" + chr(34) + href(t) + chr(34) + ">" + esc(lab) + "</a>") if t in PICKED else esc(lab)}</td><td><b>{esc(lw)}</b><br><small>{esc(lp[1])}</small></td><td class="p">{eur(eff_unit(lp))}/{e}</td><td>{esc(hw)}</td><td class="p">{eur(eff_unit(hp))}/{e}</td></tr>'
                     for lab, t, lw, lp, hw, hp, e, n in rijen) + '</tbody></table></div>'
           + f'<p class="note">Goedkoopste vergelijkbare product per supermarkt (zonder biologische winkels), prijs per kilo, liter of stuk, inclusief lopende aanbiedingen. Bijgewerkt op {DATUM}. Tik op een soort voor alle prijzen per winkel.</p>')
    return tab, eerste
def _zin(r):
    if not r: return ""
    lab, t, lw, lp, hw, hp, e, n = r
    return f"{lab} is vandaag het goedkoopst bij {lw}: {eur(eff_unit(lp))} per {e} ({lp[1]}). Bij {hw} betaal je {eur(eff_unit(hp))} per {e}."
# Mandjes per categorie (zelfde eerlijke regels als het vaste mandje: alleen wat bij alle meegenomen winkels ligt).
def _mandje(lijst, minimum):
    try: res, termen = pakket_kosten(lijst, OMREKEN, minimum=minimum)
    except Exception: return None
    return (res, termen) if len(res) >= 3 and len(termen) >= minimum else None
def _ranglijst(m, eenheid="dit mandje"):
    res, termen = m
    return ('<div class="tblwrap"><table class="ptable"><thead><tr><th>#</th><th>Supermarkt</th><th style="text-align:right">Totaal</th></tr></thead><tbody>'
            + "".join(f'<tr><td>{i + 1}</td><td><a href="/supermarkt/{stores[r["si"]]["id"]}/">{esc(nm(r["si"]))}</a></td><td class="p">{eur(r["tot"])}</td></tr>' for i, r in enumerate(res))
            + f'</tbody></table></div><p class="note">{esc(eenheid[0].upper() + eenheid[1:])}: {", ".join(esc(t) for t in termen)}. Per winkel het voordeligste vergelijkbare product voor dezelfde hoeveelheid, inclusief lopende aanbiedingen. Bijgewerkt op {DATUM}.</p>')
def _mzin(m, wat):
    if not m: return ""
    res, termen = m; lo, hi = res[0], res[-1]
    return f"Voor {wat} is {nm(lo['si'])} vandaag het goedkoopst: {len(termen)} producten kosten daar {eur(lo['tot'])}, bij {nm(hi['si'])} {eur(hi['tot'])} ({round((hi['tot'] / lo['tot'] - 1) * 100)}% meer)."
_GF = [("bananen", 1, "kg"), ("appels", 1, "kg"), ("peren", 1, "kg"), ("sinaasappels", 1, "kg"), ("mandarijnen", 1, "kg"), ("druiven", .5, "kg"), ("aardappelen", 2, "kg"), ("uien", 1, "kg"),
       ("wortels", 1, "kg"), ("tomaten", .5, "kg"), ("komkommer", 1, "st"), ("paprika", .5, "kg"), ("broccoli", .5, "kg"), ("champignons", .25, "kg"), ("prei", .5, "kg"), ("courgette", .5, "kg"), ("ijsbergsla", 1, "st"), ("spinazie", .3, "kg")]
_VL = [("kipfilet", .5, "kg"), ("kippendijen", .5, "kg"), ("gehakt", .5, "kg"), ("rundergehakt", .5, "kg"), ("speklapjes", .5, "kg"), ("varkenshaas", .5, "kg"), ("hamburgers", .4, "kg"),
       ("rookworst", .275, "kg"), ("shoarma", .4, "kg"), ("slavinken", .4, "kg"), ("ham", .15, "kg"), ("kipdrumsticks", 1, "kg")]
_gf_m, _vl_m = _mandje(_GF, 8), _mandje(_VL, 6)
_pk = PAK if PAK and len(PAK) >= 3 else None
_pk_m = (_pk, PAKTERMEN) if _pk else None
# Grootste prijsverschillen per product in het vaste mandje (link alleen naar productpagina's die gebouwd worden; 'cola' is een categorie)
_versch = []
if _pk:
    for i, t in enumerate(PAKTERMEN):
        vals = sorted((r["regels"][i][1], r["si"]) for r in _pk)
        if vals[0][0] > 0: _versch.append((vals[-1][0] / vals[0][0], t, vals[0], vals[-1]))
    _versch.sort(reverse=True)
_versch_tab = ('<div class="tblwrap"><table class="ptable"><thead><tr><th>Product</th><th>Goedkoopst</th><th>Duurst</th><th style="text-align:right">Verschil</th></tr></thead><tbody>'
    + "".join(f'<tr><td>{(chr(60) + "a href=" + chr(34) + "/vergelijk/" + slug(t) + "/" + chr(34) + ">" + esc(cap(t)) + "</a>") if t in PICKED else esc(cap(t))}</td><td>{esc(nm(lo[1]))} {eur(lo[0])}</td><td>{esc(nm(hi[1]))} {eur(hi[0])}</td><td class="p">{round((f - 1) * 100)}%</td></tr>' for f, t, lo, hi in _versch[:10])
    + f'</tbody></table></div><p class="note">Prijs voor dezelfde hoeveelheid uit het vaste mandje, bij de {len(_pk) if _pk else 0} vergeleken supermarkten. Bijgewerkt op {DATUM}.</p>') if _versch else ""
_kof_tab, _kof1 = _soort([("koffiebonen", "Koffiebonen"), ("filterkoffie", "Filterkoffie (gemalen)"), ("koffiepads", "Koffiepads"), ("koffiecups", "Koffiecups"), ("oploskoffie", "Oploskoffie")])
_was_tab, _was1 = _soort([("wasmiddel-vloeibaar", "Vloeibaar wasmiddel"), ("waspoeder", "Waspoeder"), ("wascapsules", "Wascapsules"), ("wasverzachter", "Wasverzachter")])
_hond_tab, _hond1 = _soort([("hondenbrokken", "Hondenbrokken"), ("hondenvoer", "Hondenvoer (nat)"), ("kattenbrokken", "Kattenbrokken"), ("kattenvoer-natvoer", "Kattenvoer (nat)"), ("kattenbakvulling", "Kattenbakvulling")])

KB = [
 ("prijs-per-kilo", "Prijs per kilo of liter: zo vergelijk je eerlijk", "📏",
  "Een groot pak lijkt duur, maar is vaak goedkoper. Kijk daarom naar de prijs per kilo of liter.",
  [("Waarom de prijs per kilo?", "<p>Verpakkingen verschillen in grootte. Een pak van 500 gram voor € 2 is even duur als een pak van 1 kilo voor € 4. De prijs per kilo laat dat meteen zien.</p>"),
   ("Zo reken je het uit", "<p>Deel de prijs door het gewicht in kilo. Voorbeeld: € 1,80 voor 300 gram is € 1,80 ÷ 0,3 = <b>€ 6 per kilo</b>.</p><p>Bij drinken deel je door het aantal liter. Bij wc-papier of eieren kijk je naar de prijs per stuk.</p>"),
   ("Let op bij grote pakken", "<p>Groot is niet altijd goedkoper. Soms is een aanbieding op een klein pak voordeliger. En koop alleen groot als je het ook opmaakt.</p>")],
  [("Waar staat de prijs per kilo?", "In de winkel staat hij klein op het prijskaartje. Op deze site staat bij elk product de prijs per kilo, liter of stuk."),
   ("Is een grote verpakking altijd goedkoper?", "Nee. Meestal wel, maar niet altijd. Vergelijk daarom de prijs per kilo of liter.")],
  [("/", "Vergelijk je boodschappen"), ("/vergelijk/", "Alle producten")]),
 ("huismerk-of-a-merk", "Huismerk of A-merk: wat is het verschil?", "🏷️",
  f"Huismerken zijn vandaag gemiddeld {_huis_pct}% goedkoper dan A-merken. Vaak is de kwaliteit vergelijkbaar.",
  [("Wat is een huismerk?", "<p>Een huismerk is het eigen merk van de supermarkt, zoals AH, Jumbo, G’woon of 1 de Beste. Een A-merk is een bekend merk, zoals Calvé, Coca-Cola of Lay’s.</p>"),
   ("Waarom is een huismerk goedkoper?", "<p>De supermarkt hoeft weinig reclame te maken. Ook worden huismerken vaak in dezelfde fabrieken gemaakt als A-merken.</p>"),
   ("Is een huismerk slechter?", "<p>Niet per se. De Consumentenbond vindt huismerken in tests regelmatig even goed of beter. De smaak kan wel verschillen. Probeer het gewoon eens.</p>")],
  [("Hoeveel bespaar je met huismerken?", f"Vandaag gemiddeld {_huis_pct}% per kilo of liter. Per product verschilt het."),
   ("Welke huismerken zijn er?", "Bijvoorbeeld AH, Jumbo, PLUS, Spar, G’woon (Hoogvliet, DekaMarkt), 1 de Beste (Dirk) en de eigen merken van Lidl en Aldi.")],
  [("/huismerk-of-a-merk/", "Huismerk of A-merk per product vergeleken")]),
 ("aanbiedingen-uitgelegd", "1+1 gratis, 2e halve prijs: hoeveel korting is het echt?", "🔥",
  "Niet elke actie is evenveel waard. Hier zie je in één oogopslag hoeveel korting je echt krijgt.",
  [("Korting per actie", '<div class="tblwrap"><table class="ptable"><thead><tr><th>Actie</th><th style="text-align:right">Echte korting</th></tr></thead><tbody>'
    "<tr><td>1+1 gratis</td><td class=p><b>50%</b></td></tr><tr><td>2+1 gratis</td><td class=p><b>33%</b></td></tr><tr><td>3+1 gratis</td><td class=p><b>25%</b></td></tr>"
    "<tr><td>2e halve prijs</td><td class=p><b>25%</b></td></tr><tr><td>2 voor de prijs van 1,5</td><td class=p><b>25%</b></td></tr><tr><td>2e gratis bij 3 stuks (3 voor 2)</td><td class=p><b>33%</b></td></tr></tbody></table></div>"
    "<p class=note>De korting geldt alleen als je het volle aantal koopt.</p>"),
   ("Is een aanbieding altijd goedkoper?", "<p>Nee. Soms is hetzelfde product bij een andere supermarkt zonder actie nog goedkoper. Of een huismerk is goedkoper dan het A-merk in de aanbieding. Daarom tonen wij bij aanbiedingen of het een <b>echte korting</b> is.</p>"),
   ("Slim omgaan met acties", "<ul><li>Koop alleen wat je echt gebruikt.</li><li>Let op de houdbaarheid bij 1+1 gratis.</li><li>Sla houdbare producten in als ze in de aanbieding zijn.</li></ul>")],
  [("Hoeveel is 1+1 gratis?", "50% korting, als je er twee koopt."), ("Hoeveel is 2e halve prijs?", "25% korting op het totaal, als je er twee koopt.")],
  [("/aanbiedingen/", "Aanbiedingen van deze week")]),
 ("weekmenu-maken", "Een weekmenu maken: zo bespaar je tijd en geld", "📅",
  "Met een weekmenu doe je één keer boodschappen en gooi je minder weg.",
  [("Waarom een weekmenu?", "<ul><li>Je koopt alleen wat je nodig hebt.</li><li>Ingrediënten die in meer gerechten zitten, koop je één keer.</li><li>Je hoeft niet elke dag na te denken over eten.</li></ul>"),
   ("Zo maak je een weekmenu", "<ol><li>Kijk wat je nog in huis hebt.</li><li>Kies 5 tot 7 gerechten. Wissel af: aardappels, pasta, rijst.</li><li>Maak één boodschappenlijst.</li><li>Kijk welke supermarkt voor die lijst het goedkoopst is.</li></ol>"),
   ("Liever kant-en-klaar?", f"<p>Wij maken elke dag een {_l('/maaltijden/weekmenu/', 'goedkoop weekmenu met boodschappenlijst')}. Er zijn ook weekmenu’s voor glutenvrij, vegan, halal en meer.</p>")],
  [("Hoeveel bespaar je met een weekmenu?", "Je koopt minder los en gooit minder weg. Dat scheelt al snel tientallen euro’s per maand."),
   ("Wat zijn goedkope gerechten?", "Stamppot, pasta, rijst met groente, soep en ovenschotels met aardappel zijn vaak het goedkoopst.")],
  [("/maaltijden/weekmenu/", "Goedkoop weekmenu"), ("/maaltijden/goedkoop-avondeten/", "De 10 goedkoopste maaltijden")]),
 ("klein-budget", "Boodschappen doen met een klein budget", "💶",
  "Weinig geld voor boodschappen? Met deze stappen kom je verder." + (f" Zuinig eten kan nu al vanaf {_pp_week} per persoon per week." if _pp_week else ""),
  [("1. Weet wat je uitgeeft", "<p>Schrijf een week lang op wat je aan boodschappen uitgeeft. Dan weet je waar je kunt besparen.</p>"),
   ("2. Maak een lijst en houd je eraan", "<p>Zonder lijst koop je meer. Zet alles op je lijst en koop niets extra.</p>"),
   ("3. Kies de goedkoopste winkel voor jouw lijst", f"<p>Elke supermarkt is ergens goedkoop in. {_l('/', 'Vergelijk je eigen lijst')} en zie waar je het minst betaalt.</p>"),
   ("4. Kies huismerken en basisproducten", "<p>Huismerken, aardappels, rijst, pasta, peulvruchten en seizoensgroente zijn goedkoop en voedzaam.</p>"),
   ("5. Kook zelf en vries in", "<p>Kook voor meer dagen en vries porties in. Kant-en-klaar is bijna altijd duurder.</p>"),
   ("Hulp nodig?", "<p>Kom je niet rond? Je gemeente kan helpen, bijvoorbeeld met gratis budgetcoaching of schuldhulpverlening. Ook de Voedselbank kan helpen als het echt niet lukt.</p>")],
  [("Hoeveel geld heb je nodig voor boodschappen?", f"Zuinig eten kost nu ongeveer {_pp_week} per persoon per week bij de goedkoopste supermarkt." if _pp_week else "Dat hangt af van je huishouden. Bekijk onze pagina over boodschappen per week."),
   ("Waar vind ik hulp bij geldzorgen?", "Bij je gemeente. Die biedt gratis hulp, zoals budgetcoaching en schuldhulpverlening.")],
  [("/boodschappen-per-week/", "Wat kosten boodschappen per week?"), ("/eten-voor-50-euro-per-week/", "Eten voor 50 euro per week"), ("/voor-hulpverleners/", "Voor budgetcoaches en hulpverleners")]),
 ("tht-en-tgt", "THT en TGT: wat is het verschil?", "📆",
  "Veel eten wordt weggegooid terwijl het nog goed is. Het verschil tussen THT en TGT helpt je besparen.",
  [("Tenminste houdbaar tot (THT)", "<p>Na deze datum is het product meestal nog goed. Kijk, ruik en proef. Denk aan rijst, pasta, koek en conserven.</p>"),
   ("Te gebruiken tot (TGT)", "<p>Na deze datum niet meer eten. Dit staat op bederfelijke producten zoals vers vlees, vis en sommige zuivel.</p>"),
   ("Zo gooi je minder weg", "<ul><li>Zet nieuwe boodschappen achter de oude.</li><li>Vries brood, vlees en restjes op tijd in.</li><li>Koop niet meer dan je nodig hebt.</li></ul>")],
  [("Mag je eten na de THT-datum?", "Meestal wel. Kijk, ruik en proef eerst."), ("Mag je eten na de TGT-datum?", "Nee, dat kan ongezond zijn.")],
  [("/besparen/", "Meer bespaartips")]),
 ("statiegeld", "Statiegeld: hoeveel krijg je terug?", "♻️",
  "Op flessen en blikjes betaal je statiegeld. Lever ze in, dan krijg je het terug.",
  [("Hoeveel statiegeld?", '<div class="tblwrap"><table class="ptable"><tbody><tr><td>Blikje</td><td class=p><b>€ 0,15</b></td></tr><tr><td>Plastic fles tot 1 liter</td><td class=p><b>€ 0,15</b></td></tr><tr><td>Plastic fles groter dan 1 liter</td><td class=p><b>€ 0,25</b></td></tr><tr><td>Glazen bierflesje</td><td class=p><b>€ 0,10</b></td></tr><tr><td>Bierkrat (met flesjes)</td><td class=p><b>€ 3,90</b></td></tr></tbody></table></div>'),
   ("Waar lever je ze in?", "<p>Bij bijna elke supermarkt, in de inleverautomaat. Je krijgt een bon die je bij de kassa verrekent.</p>"),
   ("Telt statiegeld mee in de prijs?", "<p>Op deze site vergelijken we de prijs zonder statiegeld, zoals de supermarkten die tonen. Je krijgt het statiegeld terug als je inlevert.</p>")],
  [("Hoeveel statiegeld op een blikje?", "Op een blikje zit 15 cent statiegeld."), ("Hoeveel statiegeld op een grote fles?", "25 cent voor plastic flessen groter dan 1 liter.")],
  [("/categorie/frisdrank-en-sap/", "Frisdrank en sap vergelijken")]),
 ("seizoensgroente", "Seizoensgroente: wat is nu goedkoop?", "🥕",
  "Groente uit het seizoen is vaak goedkoper en lekkerder. Hier zie je wat er per seizoen veel is.",
  [("Lente (maart – mei)", "<p>Asperges, spinazie, radijs, rabarber, bosui.</p>"),
   ("Zomer (juni – augustus)", "<p>Tomaten, komkommer, courgette, sperziebonen, paprika, aardbeien.</p>"),
   ("Herfst (september – november)", "<p>Pompoen, champignons, rode kool, prei, appels, peren.</p>"),
   ("Winter (december – februari)", "<p>Boerenkool, zuurkool, spruitjes, winterpeen, knolselderij, witlof.</p>"),
   ("Tip", "<p>Diepvriesgroente is het hele jaar goedkoop en net zo gezond. Handig als iets niet in het seizoen is.</p>")],
  [("Waarom is seizoensgroente goedkoper?", "Er is dan veel van, en het hoeft niet van ver te komen of in een kas te groeien."),
   ("Is diepvriesgroente gezond?", "Ja. Het wordt vers ingevroren en houdt zijn vitamines goed.")],
  [("/categorie/groente-en-aardappelen/", "Groente en aardappelen vergelijken")]),
 ("dieet-op-het-etiket", "Glutenvrij, lactosevrij, vegan, halal: wat betekent het?", "🔎",
  "Wat betekenen de woorden op de verpakking? Kort uitgelegd.",
  [("Glutenvrij", "<p>Zonder gluten uit tarwe, rogge en gerst. Belangrijk bij coeliakie. Glutenvrij betekent hoogstens 20 mg gluten per kilo.</p>"),
   ("Lactosevrij", "<p>Zonder melksuiker. Het is wel gewoon koemelk. Niet geschikt bij een koemelkallergie.</p>"),
   ("Vegan", "<p>Helemaal plantaardig: geen vlees, vis, melk, ei of honing. Ook geschikt bij een koemelk- of ei-allergie, maar check ‘kan sporen bevatten’.</p>"),
   ("Vegetarisch", "<p>Geen vlees en vis, maar wel melk en ei.</p>"),
   ("Halal", "<p>Toegestaan volgens de islam: geen varkensvlees en geen alcohol. Vlees moet halal geslacht zijn.</p>"),
   ("Koosjer", "<p>Volgens de joodse spijswetten: geen varkensvlees of schaaldieren, en vlees en zuivel niet samen.</p>")],
  [("Is lactosevrij hetzelfde als zuivelvrij?", "Nee. Lactosevrije melk is koemelk zonder melksuiker. Zuivelvrij betekent helemaal zonder melk."),
   ("Is vegan ook glutenvrij?", "Nee, niet vanzelf. Vegan brood bevat bijvoorbeeld vaak gluten.")],
  [("/dieet/", "Dieet en leefstijl"), ("/allergie/", "Boodschappen bij een allergie")]),
 ("goedkoopste-supermarkt-uitleg", "Welke supermarkt is het goedkoopst?", "🏆",
  "Dat hangt af van wat je koopt. Elke supermarkt is ergens goedkoop in.",
  [("Geen vaste winnaar", "<p>De ene winkel is goedkoop in zuivel, de andere in vlees of drinken. Daarom verschilt de goedkoopste winkel per boodschappenlijst.</p>"),
   ("Zo vind je jouw goedkoopste winkel", f"<ol><li>Zet je vaste boodschappen op je lijst.</li><li>Kies de winkels bij jou in de buurt.</li><li>Zie welke winkel voor jouw lijst het goedkoopst is.</li></ol><p>{_l('/', 'Probeer het nu')}.</p>"),
   ("Ons vaste mandje", f"<p>Elke maand vergelijken we een vast mandje met dezelfde producten. {_l('/goedkoopste-supermarkt/', 'Bekijk de uitslag')}.</p>")],
  [("Is Lidl of Aldi altijd het goedkoopst?", "Vaak wel voor basisproducten, maar niet altijd. Andere winkels hebben soms goedkopere huismerken of aanbiedingen."),
   ("Krijgt een supermarkt een betere plek als hij betaalt?", "Nee. Geen enkele supermarkt betaalt voor een plek. De volgorde is puur uitgerekend.")],
  [("/goedkoopste-supermarkt/", "Goedkoopste supermarkt van deze maand"), ("/zo-vergelijken-wij/", "Zo vergelijken wij")]),
 ("invriezen", "Invriezen: zo bespaar je op boodschappen", "🧊",
  "Met de vriezer gooi je minder weg en kun je aanbiedingen slim gebruiken.",
  [("Wat kun je goed invriezen?", "<ul><li>Brood (in plakken)</li><li>Vlees en vis, zo vers mogelijk</li><li>Soep, saus en restjes</li><li>Geraspte kaas</li><li>Gesneden groente en fruit</li></ul>"),
   ("Wat kun je beter niet invriezen?", "<ul><li>Sla en komkommer</li><li>Gekookte aardappelen (worden melig)</li><li>Rauwe eieren in de schaal</li></ul>"),
   ("Tips", "<ul><li>Schrijf de datum op de zak.</li><li>Vries plat in: dat ontdooit sneller.</li><li>Ontdooi vlees in de koelkast.</li></ul>")],
  [("Hoe lang kun je vlees invriezen?", "Meestal 3 tot 6 maanden. Gehakt korter, ongeveer 3 maanden."),
   ("Mag je ontdooid eten opnieuw invriezen?", "Rauw ontdooid vlees niet. Als je het eerst kookt, mag het gerecht wel weer de vriezer in.")],
  [("/besparen/", "Meer bespaartips"), ("/maaltijden/", "Goedkope maaltijden")]),
]
if _gf_m: KB.append(("goedkoopste-supermarkt-groente-fruit", "Goedkoopste supermarkt voor groente en fruit", "🥦", _mzin(_gf_m, "groente en fruit"),
  [("Ranglijst van vandaag", _ranglijst(_gf_m, "groente- en fruitmandje")),
   ("Zo bespaar je op groente en fruit", "<ul><li>Koop wat in het seizoen is: dan is het goedkoper en lekkerder.</li><li>Diepvriesgroente is het hele jaar goedkoop en even gezond.</li><li>Losse groente is soms goedkoper dan voorverpakt; vergelijk de prijs per kilo.</li></ul>")],
  [("Welke supermarkt is het goedkoopst voor groente en fruit?", _mzin(_gf_m, "groente en fruit")), ("Is diepvriesgroente goedkoper?", "Vaak wel, en het is net zo gezond. Je gooit ook minder weg.")],
  [("/categorie/", "Alle categorieën"), ("/kennisbank/seizoensgroente/", "Groente van het seizoen")]))
if _vl_m: KB.append(("goedkoopste-supermarkt-vlees", "Goedkoopste supermarkt voor vlees", "🥩", _mzin(_vl_m, "vlees"),
  [("Ranglijst van vandaag", _ranglijst(_vl_m, "vleesmandje")),
   ("Zo bespaar je op vlees", "<ul><li>Kippendijen en gehakt zijn per kilo vaak goedkoper dan kipfilet of biefstuk.</li><li>Grote verpakkingen zijn per kilo goedkoper: vries porties in.</li><li>Vlees is vaak in de aanbieding: kijk naar de acties van deze week.</li><li>Eet een paar dagen per week vegetarisch; peulvruchten en eieren zijn goedkoop.</li></ul>")],
  [("Welke supermarkt is het goedkoopst voor vlees?", _mzin(_vl_m, "vlees")), ("Mag je vlees invriezen?", "Ja, vers vlees kan tot de datum op de verpakking in de vriezer. Ontdooi het in de koelkast.")],
  [("/aanbiedingen/", "Aanbiedingen van deze week"), ("/kennisbank/invriezen/", "Slim invriezen")]))
if _pk_m: KB.append(("wat-kost-een-boodschappenmandje", "Wat kost een gemiddeld boodschappenmandje?", "🧺",
  f"Ons vaste mandje van {len(PAKTERMEN)} gewone boodschappen kost vandaag gemiddeld {eur(statistics.mean(r['tot'] for r in _pk))}: van {eur(_pk[0]['tot'])} bij {nm(_pk[0]['si'])} tot {eur(_pk[-1]['tot'])} bij {nm(_pk[-1]['si'])}.",
  [("Het mandje per supermarkt", _ranglijst(_pk_m, "het vaste mandje")),
   ("Wat zit erin?", "<p>Gewone boodschappen voor een huishouden: zuivel, brood en beleg, groente en fruit, vlees, pasta en rijst, drinken en schoonmaakmiddelen. Per winkel het voordeligste vergelijkbare product, voor dezelfde hoeveelheid. Waarom het aantal per dag kan verschillen, lees je op <a href=\"/zo-vergelijken-wij/\">zo vergelijken wij</a>.</p>"),
   ("Wat geef jij uit?", "<p>Zet je eigen boodschappen op <a href=\"/\">je lijst</a> en zie wat ze bij elke supermarkt kosten. Het Nibud geeft richtbedragen per huishouden; met de goedkoopste supermarkt en huismerken zit je daar vaak flink onder.</p>")],
  [("Wat kost een boodschappenmandje?", f"Vandaag gemiddeld {eur(statistics.mean(r['tot'] for r in _pk))} voor {len(PAKTERMEN)} gewone boodschappen, afhankelijk van de supermarkt."),
   ("Welke supermarkt is het goedkoopst?", f"Voor ons vaste mandje is dat vandaag {nm(_pk[0]['si'])} met {eur(_pk[0]['tot'])}.")],
  [("/goedkoopste-supermarkt/", "Goedkoopste supermarkt"), ("/prijsindex/", "Prijsindex: worden boodschappen duurder?"), ("/boodschappen-per-week/", "Boodschappen per week")]))
if _versch: KB.append(("prijsverschillen-supermarkten", "Prijsverschillen tussen supermarkten: bij deze producten scheelt het het meest", "↔️",
  f"Voor exact dezelfde boodschappen betaal je bij {nm(_pk[-1]['si'])} {round((_pk[-1]['tot'] / _pk[0]['tot'] - 1) * 100)}% meer dan bij {nm(_pk[0]['si'])}. Per product is het verschil soms veel groter.",
  [("Grootste verschillen per product", _versch_tab),
   ("Wat betekent dit voor jou?", "<p>Geen enkele supermarkt is overal het goedkoopst. Bij de ene winkel is vlees voordelig, bij de andere groente of drinken. Doe je je boodschappen bij één winkel, kies dan de winkel die voor <b>jouw</b> lijst het goedkoopst is.</p>")],
  [("Hoe groot zijn de prijsverschillen tussen supermarkten?", f"Voor ons vaste mandje {round((_pk[-1]['tot'] / _pk[0]['tot'] - 1) * 100)}% tussen de goedkoopste en de duurste. Per product kan het meer dan het dubbele schelen."),
   ("Is één supermarkt altijd het goedkoopst?", "Nee. Per product verschilt het. Vergelijk daarom je eigen lijst.")],
  [("/", "Vergelijk je eigen lijst"), ("/goedkoopste-supermarkt/", "Goedkoopste supermarkt")]))
KB.append(("voorraadkast", "Een slimme voorraadkast: zo bespaar je zonder te hamsteren", "🏠",
  "Met een kleine, bijgehouden voorraad koop je niets dubbel, vul je aan als het in de aanbieding is en hoef je minder vaak extra naar de winkel.",
  [("Wat is een slimme voorraadkast?", "<p>Een voorraadkast is geen bunker vol blikken. Het is een vaste, kleine voorraad van producten die je vaak gebruikt en die lang goed blijven. Per product spreek je af wat je minimaal in huis wilt hebben. Kom je daaronder, dan zet je het op je lijst.</p>"),
   ("Welke producten horen erin?", "<ul><li><b>Huishouden:</b> " + _l("/vergelijk/toiletpapier/", "toiletpapier") + ", " + _l("/vergelijk/vaatwastabletten/", "vaatwastabletten") + ", " + _l("/vergelijk/afwasmiddel/", "afwasmiddel") + "</li>"
    "<li><b>Voorraadkast:</b> " + _l("/vergelijk/rijst/", "rijst") + ", " + _l("/vergelijk/spaghetti/", "pasta") + ", " + _l("/vergelijk/tomatenblokjes/", "tomatenblokjes") + ", " + _l("/vergelijk/pindakaas/", "pindakaas") + "</li>"
    "<li><b>Verzorging:</b> " + _l("/vergelijk/tandpasta/", "tandpasta") + ", " + _l("/vergelijk/shampoo/", "shampoo") + "</li>"
    "<li><b>Koffie:</b> " + _l("/vergelijk/koffiebonen/", "koffiebonen") + " of " + _l("/vergelijk/koffiepads/", "pads") + "</li></ul>"
    "<p>Verse producten zoals melk, groente en vlees horen er niet in: die bederven. Wil je die langer bewaren, lees dan " + _l("/kennisbank/invriezen/", "wat je goed kunt invriezen") + ".</p>"),
   ("Zo bespaar je ermee", "<ul><li><b>Aanvullen in de aanbieding.</b> Houdbare producten koop je als ze afgeprijsd zijn. " + _l("/kennisbank/echte-aanbieding-herkennen/", "Zo herken je een echte aanbieding") + ".</li>"
    "<li><b>Niets dubbel kopen.</b> Je weet wat je nog hebt, ook als je huisgenoot al boodschappen deed.</li>"
    "<li><b>Minder extra ritjes.</b> Wie voor één vergeten product naar de winkel gaat, koopt meestal meer.</li>"
    "<li><b>Let op de prijs per kilo.</b> Een grote verpakking is niet altijd goedkoper. " + _l("/kennisbank/prijs-per-kilo/", "Prijs per kilo uitgelegd") + ".</li></ul>"),
   ("Hamsteren? Liever niet", "<p>Koop niet meer dan je in een paar weken gebruikt. Een te grote voorraad kost geld dat je nu niet hebt, neemt ruimte in en verloopt soms toch. Een minimum van één tot twee keer je weekverbruik is genoeg.</p>"),
   ("Bijhouden zonder gedoe", "<p>Op Boodschappenvergelijk kun je je voorraad gratis bijhouden, ook samen met je huisgenoten. Je ziet meteen wat bijna op is en zet het in één tik op je lijst. " + _l("/voorraad-bijhouden/", "Zo werkt voorraad bijhouden") + ".</p>")],
  [("Hoeveel voorraad moet je in huis hebben?", "Genoeg tot je volgende keer boodschappen doet, plus een kleine reserve. Voor de meeste producten is één tot twee keer je weekverbruik genoeg."),
   ("Welke producten zijn het voordeligst om op voorraad te kopen?", "Producten die lang goed blijven en vaak in de aanbieding zijn: toiletpapier, wasmiddel, vaatwastabletten, koffie, pasta, rijst en blikken. Vergelijk wel de prijs per kilo of per stuk.")],
  [("/voorraad-bijhouden/", "Voorraad bijhouden met een minimum"), ("/aanbiedingen/", "Aanbiedingen van deze week"), ("/online-boodschappen/", "Online supermarkten vergelijken"), ("/besparen/", "Meer bespaartips")]))
KB.append(("goedkoop-boodschappen-gezin", "Goedkoop boodschappen doen met een gezin", "👨‍👩‍👧",
  "Met een gezin tellen kleine verschillen op. Met een weekmenu, huismerken en de goedkoopste winkel voor jouw lijst houd je elke week meer over.",
  [("1. Plan de week", "<p>Maak een weekmenu en één boodschappenlijst. Kies gerechten die ingrediënten delen, zoals gehakt voor macaroni en voor gehaktballen. Ons <a href=\"/maaltijden/weekmenu/\">goedkope weekmenu</a> rekent het voor je uit.</p>"),
   ("2. Kies de goedkoopste winkel voor jouw lijst", "<p>Zet alles op <a href=\"/\">je lijst</a>. De site rekent uit bij welke supermarkt alles samen het minst kost. Met <a href=\"/\">samen een lijst delen</a> kan iedereen in huis aanvullen.</p>"),
   ("3. Huismerk en grote verpakkingen", f"<p>Huismerken zijn vandaag gemiddeld {_huis_pct}% goedkoper dan A-merken. Grote pakken pasta, rijst, yoghurt en wasmiddel zijn per kilo of liter meestal goedkoper.</p>"),
   ("4. Lunch en tussendoortjes zelf maken", "<p>Brood smeren en fruit meegeven is veel goedkoper dan losse koeken en pakjes. Zie de <a href=\"/lunchtrommel/\">lunchtrommel-tips</a>.</p>"),
   ("5. Kook groot, vries in", "<p>Kook dubbel en vries een portie in. Zo heb je een avond zonder kosten of afhaal.</p>")],
  [("Wat kosten boodschappen voor een gezin?", "Dat hangt af van je lijst en je winkel. Gebruik het weekmenu op deze site om te zien wat een week avondeten voor 4 personen vandaag kost."),
   ("Hoe bespaar ik het meest?", "Plan de week, kies huismerken en doe je boodschappen bij de winkel die voor jouw lijst het goedkoopst is.")],
  [("/maaltijden/weekmenu/", "Goedkoop weekmenu"), ("/boodschappen-per-week/", "Boodschappen per week"), ("/lunchtrommel/", "Lunchtrommel")]))
KB.append(("echte-aanbieding-herkennen", "Zo herken je een echte aanbieding", "🔍",
  "Niet elke aanbieding is echt voordelig. Soms is de normale prijs vlak ervoor verhoogd, of is een ander product zonder actie nog goedkoper.",
  [("Vergelijk met de normale prijs", "<p>Wij bewaren elke dag de prijzen. Bij een aanbieding zie je of de prijs nu echt <b>lager dan normaal</b> is. Normaal is het midden van de laatste 30 metingen bij die winkel.</p>"),
   ("Kijk naar de prijs per kilo", "<p>Een actie op een klein pak kan per kilo duurder zijn dan een groot pak zonder actie. Of een huismerk is zonder korting goedkoper dan een A-merk in de aanbieding.</p>"),
   ("Vaak in de aanbieding? Niet hamsteren", "<p>Bij veel acties staat hoe vaak het product de weken ervoor in de aanbieding was. Is dat vaak, dan komt de korting snel terug en hoef je niet in te slaan.</p>"),
   ("Reken de korting uit", "<p>1+1 gratis is 50% korting, 2e halve prijs maar 25%. Zie <a href=\"/kennisbank/aanbiedingen-uitgelegd/\">hoeveel korting een actie echt is</a>.</p>")],
  [("Hoe weet ik of een aanbieding echt is?", "Vergelijk met de normale prijs en met de prijs per kilo bij andere winkels. Op deze site zie je bij elke actie of de prijs lager is dan normaal."),
   ("Zijn aanbiedingen altijd goedkoper?", "Nee. Soms is hetzelfde product elders zonder actie goedkoper, of is een huismerk voordeliger.")],
  [("/aanbiedingen/", "Aanbiedingen van deze week"), ("/kennisbank/wanneer-nieuwe-aanbiedingen/", "Wanneer beginnen de nieuwe aanbiedingen?")]))
if _kof_tab: KB.append(("koffie-goedkoopst", "Waar is koffie het goedkoopst? Bonen, filter, pads en cups", "☕", _zin(_kof1),
  [("Prijzen van vandaag", _kof_tab),
   ("Welke soort is het voordeligst?", "<p>Per kopje zijn koffiebonen en filterkoffie bijna altijd het goedkoopst. Pads en vooral cups kosten per kilo vele malen meer, omdat je voor het gemak en de verpakking betaalt.</p>"),
   ("Zo bespaar je op koffie", "<ul><li>Vergelijk de prijs per kilo, niet per pak.</li><li>Huismerk koffie is vaak flink goedkoper dan een A-merk.</li><li>Koffie is houdbaar: sla in als het in de aanbieding is.</li></ul>")],
  [("Waar is koffie het goedkoopst?", _zin(_kof1)), ("Zijn koffiecups duur?", "Ja, per kilo zijn cups en capsules veel duurder dan bonen of filterkoffie. Vergelijk de prijs per kilo in de tabel.")],
  [("/vergelijk/koffiebonen/", "Koffiebonen vergelijken"), ("/huismerk-of-a-merk/", "Huismerk of A-merk"), ("/aanbiedingen/", "Aanbiedingen van deze week")]))
if _was_tab: KB.append(("wasmiddel-goedkoopst", "Goedkoopste wasmiddel: vloeibaar, poeder en capsules vergeleken", "🧺", _zin(_was1),
  [("Prijzen van vandaag", _was_tab),
   ("Waar moet je op letten?", "<p>Vergelijk de prijs per liter of kilo, of nog beter: per wasbeurt. Het aantal wasbeurten staat op de verpakking. Capsules zijn handig, maar per wasbeurt meestal duurder.</p>"),
   ("Zo bespaar je op wasmiddel", "<ul><li>Doseer volgens de verpakking: te veel helpt niet.</li><li>Huismerk wasmiddel wast vaak even schoon.</li><li>Wasmiddel bederft niet: koop groot als het in de aanbieding is.</li></ul>")],
  [("Wat is het goedkoopste wasmiddel?", _zin(_was1)), ("Zijn wascapsules duurder?", "Meestal wel, per wasbeurt. Ze zijn wel makkelijk te doseren.")],
  [("/vergelijk/wasmiddel-vloeibaar/", "Vloeibaar wasmiddel vergelijken"), ("/vergelijk/waspoeder/", "Waspoeder vergelijken")]))
if _hond_tab: KB.append(("dierenvoer-goedkoopst", "Goedkoopste hondenvoer en kattenvoer bij de supermarkt", "🐾", _zin(_hond1),
  [("Prijzen van vandaag", _hond_tab),
   ("Brokken of natvoer?", "<p>Per kilo zijn brokken veel goedkoper dan natvoer, want natvoer bestaat voor een groot deel uit water. Kijk bij het vergelijken dus naar de prijs per kilo binnen dezelfde soort.</p>"),
   ("Zo bespaar je op dierenvoer", "<ul><li>Huismerk dierenvoer voldoet vaak aan dezelfde eisen.</li><li>Grote zakken brokken zijn per kilo goedkoper.</li><li>Vraag je dierenarts bij een speciaal dieet.</li></ul>")],
  [("Waar is hondenvoer het goedkoopst?", _zin(_hond1)), ("Is supermarkt-dierenvoer goed genoeg?", "Volledig voer uit de supermarkt bevat alles wat een gezond dier nodig heeft. Bij een speciaal dieet geeft de dierenarts het beste advies.")],
  [("/vergelijk/hondenbrokken/", "Hondenbrokken vergelijken"), ("/vergelijk/kattenbrokken/", "Kattenbrokken vergelijken")]))

ch, cld = crumbs(("Kennisbank", None))
_kb_body = '<p><a href="/kennisbank/wanneer-nieuwe-aanbiedingen/"><b>📅 Wanneer beginnen de nieuwe aanbiedingen?</b></a> Per supermarkt de startdag van de folder.</p><ul class="alkaart">' + "".join(f'<li><p class="alkop">{ic} <a href="/kennisbank/{sl}/"><b>{esc(t)}</b></a></p><p class="sub">{esc(i)}</p></li>' for sl, t, ic, i, *_ in KB) + '</ul>'
schrijf("/kennisbank/", page("/kennisbank/", "Kennisbank: slim en goedkoop boodschappen doen",
    "Korte uitleg over slim boodschappen doen: prijs per kilo, huismerk of A-merk, aanbiedingen, weekmenu, klein budget, THT en TGT, statiegeld en meer.",
    ch + "<h1>Kennisbank</h1><p class=\"lead\">Korte uitleg over slim en goedkoop boodschappen doen.</p>", _kb_body,
    [cld, {"@context": "https://schema.org", "@type": "ItemList", "name": "Kennisbank", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/kennisbank/{k[0]}/", "name": k[1]} for i, k in enumerate(KB)]}]))
made.append(("/kennisbank/", "0.7"))
for sl, titel, ic, intro, secties, faq, links in KB:
    path = f"/kennisbank/{sl}/"
    ch, cld = crumbs(("Kennisbank", "/kennisbank/"), (titel.split(":")[0], None))
    body = "".join(f"<h2>{esc(h)}</h2>{b}" for h, b in secties)
    body += ('<h2>Handig</h2><ul class="links">' + "".join(f'<li><a href="{h}">{esc(t)}</a></li>' for h, t in links) + "</ul>") if links else ""
    andere = [k for k in KB if k[0] != sl][:4]
    body += faq_html(faq) + '<h2>Meer uitleg</h2><ul class="links">' + "".join(f'<li><a href="/kennisbank/{k[0]}/">{k[2]} {esc(k[1])}</a></li>' for k in andere) + '<li><a href="/kennisbank/">Alle artikelen</a></li></ul>'
    art = {"@context": "https://schema.org", "@type": "Article", "headline": titel, "description": intro, "inLanguage": "nl-NL",
           "author": {"@type": "Person", "name": "Erik Beltman"}, "publisher": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE},
           "dateModified": datetime.date.today().isoformat(), "mainEntityOfPage": f"{BASE}{path}"}
    desc = intro if len(intro) >= 110 else intro + " " + faq[0][1]
    desc = desc if len(desc) <= 158 else desc[:desc.rfind(" ", 0, 150)] + "…"
    schrijf(path, page(path, titel, desc, ch + f"<h1>{ic} {esc(titel)}</h1><p class=\"lead\">{esc(intro)}</p>", body, [cld, art, faq_ld(faq)]))
    made.append((path, "0.6"))
print("/kennisbank/:", len(KB), "artikelen")

# ---------- Wanneer beginnen de nieuwe aanbiedingen? (uitgerekend uit de echte einddatums) ----------
import collections as _col
_DAG = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
_start = {}
for _o in OFFERS:
    if _o.get("t"):
        try: _start.setdefault(_o["s"], _col.Counter())[(datetime.date.fromisoformat(_o["t"]).weekday() + 1) % 7] += 1
        except Exception: pass
_rij = [(w, c.most_common(1)[0][0]) for w, c in _start.items() if sum(c.values()) >= 10]
_rij.sort(key=lambda x: (x[1], NAMEN.get(x[0], x[0])))
if _rij:
    path = "/kennisbank/wanneer-nieuwe-aanbiedingen/"
    ch, cld = crumbs(("Kennisbank", "/kennisbank/"), ("Wanneer nieuwe aanbiedingen?", None))
    _tab = ('<div class="tblwrap"><table class="ptable"><thead><tr><th>Supermarkt</th><th>Nieuwe acties op</th></tr></thead><tbody>'
            + "".join(f'<tr><td><a href="/aanbiedingen/{w}/"><b>{esc(NAMEN.get(w, w))}</b></a></td><td>{_DAG[d]}</td></tr>' for w, d in _rij) + "</tbody></table></div>")
    _faq = [(f"Wanneer begint de nieuwe {'AH Bonus' if w == 'ah' else NAMEN.get(w, w) + ' folder'}?", f"De nieuwe weekacties van {NAMEN.get(w, w)} beginnen op {_DAG[d]}. Dat zien we aan de einddatums van de huidige acties.") for w, d in _rij[:6]]
    _faq.append(("Kan ik de aanbiedingen van volgende week al zien?", "Ja, zodra de supermarkt ze online zet. Albert Heijn doet dat meestal op vrijdag. Op onze pagina's 'volgende week' per supermarkt staan ze dan meteen."))
    _body = (_tab + '<p class="note">Uitgerekend uit de einddatums van alle aanbiedingen van deze week. Sommige acties lopen korter of langer.</p>'
             + '<h2>Aanbiedingen van volgende week</h2><ul class="links">' + "".join(f'<li><a href="/aanbiedingen/{w}/volgende-week/">{"AH Bonus" if w == "ah" else esc(NAMEN.get(w, w)) + " folder"} volgende week</a></li>' for w, d in _rij) + "</ul>"
             + faq_html(_faq))
    schrijf(path, page(path, "Wanneer beginnen de nieuwe aanbiedingen? Per supermarkt",
        "Op welke dag beginnen de nieuwe aanbiedingen van AH, Jumbo, Lidl, Aldi, Dirk en de andere supermarkten? Per supermarkt de startdag van de nieuwe folder.",
        ch + "<h1>📅 Wanneer beginnen de nieuwe aanbiedingen?</h1><p class=\"lead\">Per supermarkt de dag waarop de nieuwe folder begint.</p>", _body, [cld, faq_ld(_faq)]))
    made.append((path, "0.7"))
    print("/kennisbank/wanneer-nieuwe-aanbiedingen/:", _rij)
