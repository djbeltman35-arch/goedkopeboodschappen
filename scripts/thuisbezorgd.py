"""Pagina /boodschappen-thuisbezorgd/: gids over laten bezorgen, streekboxen en maaltijdboxen, met drie eigen getekende advertenties.

- Partnerlinks via Awin (102995 online supermarkt, 82075 boerenbox, 8591 receptenbox). In de advertenties nooit de naam van de partner,
  altijd het label Advertentie en rel="sponsored". Het bezorgwagentje is een eigen tekening: geen kleuren of vorm van een bestaand merk.
- Boxprijzen: gecontroleerd op CONTROLE. Zelf koken: elke dag uit het goedkope weekmenu van de site.
"""
from urllib.parse import quote
PAD = "/boodschappen-thuisbezorgd/"
CONTROLE = "31 december 2026"
BOX = {2: 8.32, 4: 6.23}  # euro per portie inclusief bezorging, 3 maaltijden per week, zonder welkomstkorting (eat.guide, 16 dec 2026)

def awin(mid, ref, doel=""):
    return f"https://www.awin1.com/cread.php?awinmid={mid}&amp;awinaffid=3152283&amp;clickref=boodschappenvergelijk-{ref}" + (f"&amp;ued={quote(doel, safe='')}" if doel else "")

def _svg(titel, inhoud):
    return f'<svg class="adbeeld" viewBox="0 0 640 320" role="img" aria-label="{titel}" preserveAspectRatio="xMidYMid slice">{inhoud}</svg>'

F = 'font-family="inherit" font-weight="800"'
def _wiel(x): return f'<circle cx="{x}" cy="262" r="27" fill="#22302a"/><circle cx="{x}" cy="262" r="13" fill="#dfe7e1"/><circle cx="{x}" cy="262" r="4" fill="#22302a"/>'
WAGEN = _svg("Bezorgwagentje met de tekst Gratis thuisbezorgd", (
    '<rect width="640" height="320" fill="#cdebf7"/><circle cx="560" cy="62" r="34" fill="#ffd43b"/>'
    '<g fill="#fff"><ellipse cx="120" cy="58" rx="46" ry="15"/><ellipse cx="150" cy="47" rx="30" ry="16"/><ellipse cx="420" cy="40" rx="38" ry="12"/></g>'
    '<g><path d="M8 262V150l42-34 42 34v112z" fill="#f3b28a"/><path d="M0 154l50-42 50 42z" fill="#a4492f"/><rect x="38" y="206" width="26" height="56" fill="#0a6239"/><rect x="26" y="164" width="20" height="22" fill="#fff6d6"/><rect x="56" y="164" width="20" height="22" fill="#fff6d6"/>'
    '<path d="M548 262V160l42-34 42 34v102z" fill="#f7d9a0"/><path d="M540 164l50-42 50 42z" fill="#7a4a35"/><rect x="578" y="206" width="26" height="56" fill="#c2412d"/><rect x="566" y="172" width="20" height="22" fill="#fff"/><rect x="596" y="172" width="20" height="22" fill="#fff"/></g>'
    '<rect y="262" width="640" height="58" fill="#7fbf6a"/><rect y="284" width="640" height="36" fill="#56635c"/><path d="M0 302h640" stroke="#fff" stroke-width="4" stroke-dasharray="34 26"/>'
    # boodschappen boven op de laadbak
    '<g><path d="M176 92c-6-26 14-40 22-22 6-22 26-14 20 8 14-6 22 8 10 16z" fill="#3f9b4b"/><path d="M250 92l10-44c2-8 14-8 16 0l8 44z" fill="#e8b765"/><path d="M262 60l12 6M259 74l16 7" stroke="#b9822f" stroke-width="4" stroke-linecap="round"/><circle cx="312" cy="78" r="16" fill="#e4483a"/><path d="M312 62c2-8 8-10 12-10" stroke="#3f7d3a" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M344 92V62l8-10h14l8 10v30z" fill="#fff"/><path d="M344 72h30v12h-30z" fill="#3b82c4"/></g>'
    '<rect x="146" y="90" width="268" height="166" rx="16" fill="#0e7c4a"/><rect x="146" y="226" width="268" height="30" fill="#0a6239"/>'
    '<path d="M414 128h52c12 0 20 5 27 16l27 44c5 8 7 15 7 24v32c0 7-5 12-12 12H414z" fill="#ffd43b"/><path d="M432 144h32c7 0 12 3 16 9l19 33h-67z" fill="#e9f7fd"/><rect x="432" y="202" width="22" height="6" rx="3" fill="#b38a00"/><circle cx="518" cy="222" r="8" fill="#fff"/>'
    f'<text x="280" y="146" text-anchor="middle" font-size="46" fill="#ffd43b" {F}>GRATIS</text><text x="280" y="184" text-anchor="middle" font-size="32" fill="#fff" {F}>thuisbezorgd</text><text x="280" y="213" text-anchor="middle" font-size="19" fill="#fff" {F}>zonder abonnement</text>'
    + _wiel(208) + _wiel(466)))
STREEK = _svg("Houten kist vol verse groente op het boerenland met de tekst Vers van de streek", (
    '<rect width="640" height="320" fill="#ffe9b8"/><circle cx="96" cy="86" r="42" fill="#ffc53d"/>'
    '<path d="M0 176c110-52 210-46 330-14s210 18 310-20v178H0z" fill="#a9cf6b"/><path d="M0 214c160-34 330-24 640 4v102H0z" fill="#6fae4d"/>'
    '<g stroke="#5a9640" stroke-width="5" fill="none"><path d="M40 320q40-60 90-92M150 320q20-60 50-96M520 320q-20-60-50-92M620 320q-40-60-90-88"/></g>'
    '<g><path d="M508 184v-58l44-32 44 32v58z" fill="#b5432f"/><path d="M498 130l54-42 54 42-8 8-46-34-46 34z" fill="#6f2a1e"/><rect x="534" y="142" width="36" height="42" fill="#fff"/><path d="M534 142l36 42M570 142l-36 42" stroke="#b5432f" stroke-width="4"/></g>'
    # groente
    '<g><path d="M214 196c-18-46 10-78 34-52 8-34 50-34 54 0 28-20 50 14 30 52z" fill="#3f8f45"/><path d="M236 190c0-20 12-34 28-36 18 0 32 14 32 36z" fill="#7cc26a"/>'
    '<g transform="rotate(-24 210 170)"><path d="M196 206l14-86 14 86z" fill="#f0832b"/><path d="M210 122c-14-20-6-32 0-36 6 4 14 16 0 36z" fill="#3f8f45"/></g><g transform="rotate(-8 186 176)"><path d="M172 214l14-80 14 80z" fill="#ff9a3d"/><path d="M186 136c-14-18-6-30 0-34 6 4 14 16 0 34z" fill="#4fa152"/></g>'
    '<circle cx="352" cy="176" r="28" fill="#e2412f"/><path d="M340 152l12 8 12-8-6 12h-12z" fill="#3f8f45"/><circle cx="396" cy="184" r="24" fill="#ef5a41"/><path d="M386 163l10 7 10-7-5 10h-10z" fill="#3f8f45"/>'
    '<path d="M428 206c-8-34 2-70 16-86 14 16 24 52 16 86z" fill="#f4d35e"/><path d="M430 206c-14-22-14-50-4-66 8 18 12 44 12 66zM458 206c14-22 14-50 4-66-8 18-12 44-12 66z" fill="#7fb94f"/></g>'
    '<g><rect x="152" y="198" width="336" height="96" rx="6" fill="#a86a35"/><rect x="152" y="198" width="336" height="28" fill="#c98948"/><rect x="152" y="232" width="336" height="28" fill="#c98948"/><rect x="152" y="266" width="336" height="28" fill="#c98948"/><rect x="152" y="198" width="18" height="96" fill="#8a5428"/><rect x="470" y="198" width="18" height="96" fill="#8a5428"/></g>'
    f'<rect x="196" y="214" width="248" height="62" rx="8" fill="#fff8e6"/><text x="320" y="243" text-anchor="middle" font-size="25" fill="#6f2a1e" {F}>Vers van de streek</text><text x="320" y="265" text-anchor="middle" font-size="16" fill="#3f7d3a" {F}>van Nederlandse boeren</text>'))
KOKEN = _svg("Koekenpan met dansende ingrediënten en de tekst Vanavond: iets nieuws", (
    '<rect width="640" height="320" fill="#3b1f4a"/><circle cx="320" cy="210" r="210" fill="#5b2d6b"/><circle cx="320" cy="210" r="140" fill="#7d3d83"/>'
    '<g fill="#ffd43b"><path d="M70 70l5 13 13 5-13 5-5 13-5-13-13-5 13-5zM566 92l5 13 13 5-13 5-5 13-5-13-13-5 13-5zM118 196l4 9 9 4-9 4-4 9-4-9-9-4 9-4zM548 176l4 9 9 4-9 4-4 9-4-9-9-4 9-4z"/></g>'
    f'<text x="320" y="52" text-anchor="middle" font-size="24" fill="#ffd43b" {F}>Vanavond op tafel:</text><text x="320" y="90" text-anchor="middle" font-size="38" fill="#fff" {F}>iets nieuws!</text>'
    # vliegende ingrediënten
    '<g><g transform="rotate(-18 214 150)"><circle cx="214" cy="150" r="25" fill="#e8412f"/><circle cx="214" cy="150" r="18" fill="#ff7a5c"/><path d="M214 134v32M198 150h32" stroke="#e8412f" stroke-width="4"/></g>'
    '<path d="M286 172c-34 4-34-44 2-46 34-2 34 44-2 46z" fill="#ffd9b8"/><path d="M270 158c4-18 26-24 34-14" stroke="#f08a5d" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M268 146l-12-10 2 18z" fill="#f08a5d"/>'
    '<g transform="rotate(20 360 146)"><path d="M344 172c-10-26-4-46 16-54 20 8 26 28 16 54z" fill="#63b358"/><path d="M360 120v50M360 140l-11-8M360 152l11-9" stroke="#2f7a38" stroke-width="3" fill="none"/></g>'
    '<path d="M404 128a30 30 0 0 1 48 36z" fill="#ffe066"/><path d="M409 131a24 24 0 0 1 38 28z" fill="#fff3b0"/><path d="M428 145l4-18M428 145l18-3" stroke="#ffd43b" stroke-width="3"/><g fill="#8fd16a"><circle cx="244" cy="196" r="8"/><circle cx="330" cy="188" r="8"/><circle cx="398" cy="194" r="8"/></g></g>'
    '<path d="M168 226h304c0 44-38 70-88 70H256c-50 0-88-26-88-70z" fill="#20242a"/><ellipse cx="320" cy="226" rx="152" ry="20" fill="#3a4048"/><ellipse cx="320" cy="226" rx="132" ry="13" fill="#f3a83b"/><g fill="#d9602b"><circle cx="270" cy="226" r="6"/><circle cx="352" cy="230" r="6"/><circle cx="310" cy="221" r="5"/><circle cx="394" cy="224" r="5"/></g><rect x="466" y="222" width="158" height="20" rx="10" fill="#c98948"/>'))

def _ad(kleur, beeld, kop, tekst, punten, url, knop, meer=""):
    return (f'<article class="kijkad {kleur}">{beeld}<div class="kin"><p class="adlabel">Advertentie</p><h3>{kop}</h3><p>{tekst}</p><ul>' + "".join(f"<li>{x}</li>" for x in punten)
            + f'</ul><a class="kknop" href="{url}" target="_blank" rel="sponsored noopener" data-bestel="advertentie">{knop} →</a>{meer}</div></article>')

def advertenties():
    boer = lambda ref, pad, t: f'<a href="{awin(82075, "gids-" + ref, "https://www.boerschappen.nl/" + pad)}" target="_blank" rel="sponsored noopener" data-bestel="advertentie">{t}</a>'
    return ('<div class="kijkads">'
        + _ad("ka-groen", WAGEN, "Boodschappen online bestellen en gratis thuisbezorgd", "Bestel in de app, zet je voeten op de bank en laat de kratten naar je voordeur rijden.",
              ["Gratis bezorgd vanaf € 45", "Zonder abonnement", "Met recepten voor het hele gezin"], awin(102995, "gids"), "Bekijk de app")
        + _ad("ka-streek", STREEK, "Streekproducten van Nederlandse boeren", "Groente van het seizoen en lekkers van de boerderij. Zo proef je weer wat er dicht bij huis groeit.",
              ["Voor 1 tot 4 personen", "Elke week overslaan, pauzeren of opzeggen", "Ophalen is gratis, bezorgen € 6,95"], awin(82075, "gids-box", "https://www.boerschappen.nl/kies-je-box/"), "Kies je streekbox",
              '<p class="kmeer">' + boer("maaltijd", "maaltijdboxen/", "Alle maaltijdboxen") + boer("specials", "specials/", "Los bestellen, zonder abonnement") + '</p>')
        + _ad("ka-koken", KOKEN, "Geen ‘wat eten we vandaag?’ meer", "Een doos vol smaak: verse ingrediënten, precies afgepast, met recepten waar je zelf niet op was gekomen.",
              ["Elke week een nieuw menu", "Precies genoeg, dus minder weggooien", "Doorlopend abonnement: sla op tijd een week over"], awin(8591, "gids", "https://marleyspoon.nl/menu"), "Bekijk het menu")
        + '</div><p class="note">De drie blokken hierboven zijn advertenties. Bestel je via zo’n link, dan krijgen wij een vergoeding. Jij betaalt niets extra. De uitleg en berekeningen hieronder staan daar los van.</p>')

def pagina(g):
    """g: de namen uit bouw_paginas.py (eur, page, schrijf, crumbs, faq_html, faq_ld, enz.)."""
    eur, DATUM, BASE = g["eur"], g["DATUM"], g["BASE"]
    wm = g["WEEKMENU_PRIJS"].get("weekmenu")
    zelf = wm[0] / 20 if wm else None
    if not zelf: print("thuisbezorgd: geen weekmenuprijs, pagina overgeslagen"); return
    b2, b4 = BOX[2], BOX[4]
    v2 = (b2 - zelf) * 2 * 3 * 52 / 12; v4 = (b4 - zelf) * 4 * 3 * 52 / 12
    ch, cld = g["crumbs"](("Thuisbezorgd", None))
    titel = "Boodschappen of maaltijdbox laten bezorgen: wat is voordelig?"
    head = (ch + '<h1>Boodschappen, streekbox of maaltijdbox laten bezorgen: wat past bij jou?</h1>'
        '<p class="lead">Drie manieren om je eten aan de deur te krijgen, met de kosten, de kleine lettertjes en een rekenhulp met de prijzen van vandaag.</p>'
        f'<div class="panel" style="background:var(--green-soft);border-color:var(--green)"><b>Kort antwoord:</b> zelf koken met gewone boodschappen is het goedkoopst: vanaf ongeveer <b>{eur(zelf)}</b> per persoon per avondmaaltijd. '
        f'Een maaltijdbox kost al snel <b>{eur(b4)} tot {eur(b2)}</b> per portie. Daar krijg je gemak, variatie en minder restjes voor terug. Een streekbox kies je vooral om de smaak en om boeren te steunen.</div>')
    rk = {"z": round(zelf, 2), "b2": b2, "b4": b4}
    import json
    body = (advertenties()
      + '<h2>De drie opties naast elkaar</h2><div class="tblwrap"><table class="ptable vglt drieopties"><thead><tr><th></th><th>Online supermarkt</th><th>Streekbox</th><th>Maaltijdbox met recepten</th></tr></thead><tbody>'
        '<tr><td><b>Wat krijg je?</b></td><td>Alles wat je normaal ook koopt</td><td>Verse producten van boeren, met of zonder recepten</td><td>Afgepaste ingrediënten met recepten</td></tr>'
        '<tr><td><b>Bezorgkosten</b></td><td>Gratis tot ongeveer € 8 per keer</td><td>Vaak een vast bedrag; ophalen kan soms gratis</td><td>Meestal een vast bedrag per box</td></tr>'
        '<tr><td><b>Abonnement</b></td><td>Niet nodig</td><td>Vaak wel, soms ook los te koop</td><td>Bijna altijd</td></tr>'
        '<tr><td><b>Ontbijt en lunch</b></td><td>Ja</td><td>Meestal niet</td><td>Nee, alleen avondeten</td></tr>'
        '<tr><td><b>Sterk punt</b></td><td>Laagste kosten van de drie</td><td>Seizoen, smaak en herkomst</td><td>Variatie zonder na te denken</td></tr>'
        '<tr><td><b>Let op</b></td><td>Minimumbedrag en bezorggebied</td><td>Je weet niet altijd wat je krijgt</td><td>Loopt door tot je hem stopt</td></tr></tbody></table></div>'
        '<p>Wil je alleen online supermarkten vergelijken? Kijk dan op <a href="/online-boodschappen/">alle bezorgkosten en prijzen naast elkaar</a>.</p>'
      + '<h2>Wat kost een maaltijdbox vergeleken met zelf koken?</h2>'
        f'<p>We vergelijken ons <a href="/maaltijden/weekmenu/">goedkope weekmenu</a> met een bekende maaltijdbox, zonder welkomstkorting en inclusief bezorging. Het weekmenu rekenen we elke dag opnieuw uit met echte supermarktprijzen.</p>'
        '<div class="tblwrap"><table class="ptable"><thead><tr><th>Per persoon, per avondmaaltijd</th><th style="text-align:right">Prijs</th></tr></thead><tbody>'
        f'<tr class="win"><td><b>Zelf koken met het goedkope weekmenu</b><span class="sub">4 personen, bij de goedkoopste supermarkt, {DATUM}</span></td><td class="p">{eur(zelf)}</td></tr>'
        f'<tr><td><b>Maaltijdbox voor 4 personen</b><span class="sub">3 maaltijden per week</span></td><td class="p">{eur(b4)}</td></tr><tr><td><b>Maaltijdbox voor 2 personen</b><span class="sub">3 maaltijden per week</span></td><td class="p">{eur(b2)}</td></tr></tbody></table></div>'
        f'<p>Eet je drie keer per week uit een box, dan betaal je met z’n tweeën ongeveer <b>{eur(v2)} per maand</b> meer dan met het goedkope weekmenu. Met z’n vieren is dat ongeveer <b>{eur(v4)}</b>.</p>'
        '<p class="note">Dit is geen vergelijking van dezelfde gerechten. In een box zit vaker vlees, vis of een bijzonder ingrediënt. Voor 2 personen kost zelf koken per persoon vaak iets meer dan voor 4.</p>'
      + '<div class="panel" id="boxhulp"><h3 style="margin-top:0">Rekenhulp: wat kost de box jou extra?</h3><p><label>Personen <select id="bxp"><option value="2">2 personen</option><option value="4">4 personen</option></select></label></p>'
        '<p><label>Maaltijden uit de box per week: <b><span id="bxt">3</span></b><br><input type="range" id="bxn" min="2" max="5" value="3" style="width:100%"></label></p><p id="bxu" aria-live="polite"></p>'
        '<p class="note" style="margin-bottom:0">Bij een ander aantal maaltijden verandert de prijs per portie iets. Zie dit als een schatting.</p></div>'
        '<script>(()=>{const D=' + json.dumps(rk) + ',g=i=>document.getElementById(i),e=v=>"€ "+v.toFixed(2).replace(".",",");function r(){const p=+g("bxp").value,n=+g("bxn").value,m=p*n*52/12;g("bxt").textContent=n;'
        'const b=m*D["b"+p],z=m*D.z;g("bxu").innerHTML="Maaltijdbox: ongeveer <b>"+e(b)+"</b> per maand.<br>Zelf koken: ongeveer <b>"+e(z)+"</b> per maand.<br>Verschil: <b>"+e(b-z)+" per maand</b>, of "+e((b-z)*12)+" per jaar."}g("bxp").onchange=r;g("bxn").oninput=r;r()})()</script>'
      + '<h2>Wanneer is een maaltijdbox tóch slim?</h2><ul>'
        '<li><b>Je haalt anders vaak eten af.</b> Dan vergelijk je niet met zelf koken, maar met een afhaalmaaltijd.</li>'
        '<li><b>Je gooit veel weg.</b> Volgens het Voedingscentrum verspilde iedereen in 2025 gemiddeld 25,5 kilo eten, goed voor ongeveer € 100 per persoon. In een box zit alleen wat je nodig hebt.</li>'
        '<li><b>Je wilt leren koken.</b> Bewaar de recepten die je lekker vindt en koop de ingrediënten daarna zelf.</li>'
        '<li><b>Je hebt een drukke periode.</b> Neem de box een paar weken en zet hem daarna weer stil.</li></ul>'
      + '<h2>Streekproducten: wat zijn dat eigenlijk?</h2>'
        '<p>Een streekproduct is gemaakt in een bepaalde streek, het liefst met grondstoffen uit die streek. Denk aan boerenkaas, appels uit de Betuwe of asperges uit Limburg. <b>Het woord zelf is niet wettelijk beschermd.</b> Iedereen mag het dus op een verpakking zetten.</p>'
        '<p>Zo controleer je of het klopt:</p><ul><li><b>Zoek de naam van de boer of de plaats.</b> Een echte aanbieder vertelt graag waar het vandaan komt.</li>'
        '<li><b>Let op een Europees keurmerk.</b> Een beschermde oorsprongsbenaming (BOB) of geografische aanduiding (BGA) is wél beschermd en gecontroleerd.</li>'
        '<li><b>Kijk naar het seizoen.</b> Nederlandse aardbeien in januari komen uit een verwarmde kas.</li></ul>'
        '<p>Wat groeit er wanneer in Nederland?</p><div class="tblwrap"><table class="ptable"><thead><tr><th>Seizoen</th><th>Volop van het land of uit bewaring</th></tr></thead><tbody>'
        '<tr><td><b>Winter</b></td><td>Boerenkool, spruitjes, prei, witlof, knolselderij, winterpeen, appels en peren</td></tr><tr><td><b>Lente</b></td><td>Asperges, spinazie, radijs, raapstelen, rabarber</td></tr>'
        '<tr><td><b>Zomer</b></td><td>Courgette, sperziebonen, tomaten, sla, aardbeien, kersen, bessen</td></tr><tr><td><b>Herfst</b></td><td>Pompoen, bloemkool, broccoli, rode kool, bieten, appels, peren, pruimen</td></tr></tbody></table></div>'
        '<p>Seizoensgroente is ook in de supermarkt vaak voordelig. <a href="/categorie/">Vergelijk groente en fruit per supermarkt</a>.</p>'
      + '<h2>Abonnement op een box: dit zijn je rechten</h2><ul>'
        '<li><b>14 dagen bedenktijd.</b> Bij een abonnement op producten dat je online afsluit, loopt je bedenktijd tot 14 dagen nadat je de eerste levering hebt gekregen. Dat staat op de site van toezichthouder ACM. Je hoeft geen reden te geven.</li>'
        '<li><b>Wat je al hebt opgegeten, betaal je wel.</b> De bedenktijd stopt het abonnement, maar maakt een geleverde en gebruikte box niet gratis.</li>'
        '<li><b>Op tijd overslaan.</b> Je moet vaak enkele dagen van tevoren doorgeven dat je een week geen box wilt, soms al 6 dagen. Ben je te laat, dan wordt hij bezorgd en betaal je.</li>'
        '<li><b>Stoppen kan zelf.</b> Dat doe je in je account van de aanbieder. Een betaalde opzegdienst heb je niet nodig.</li></ul>'
      + '<h2>Zo probeer je een box zonder dure verrassing</h2><ol>'
        '<li><b>Reken met de normale prijs.</b> Welkomstkorting is vaak verdeeld over meerdere boxen. Kijk wat je betaalt als de korting op is.</li>'
        '<li><b>Tel de bezorgkosten erbij op</b> en deel door het aantal porties.</li>'
        '<li><b>Zet meteen een herinnering in je telefoon</b> voor de laatste dag waarop je kunt overslaan of stoppen.</li>'
        '<li><b>Kies eerst de kleinste box.</b> Twee of drie maaltijden is genoeg om te merken of het bevalt.</li>'
        '<li><b>Vul aan bij de goedkoopste supermarkt.</b> Ontbijt, lunch en drinken heb je nog steeds nodig. <a href="/">Vergelijk je boodschappenlijst</a>.</li></ol>'
      + '<h2>Liever het gemak, maar niet de prijs?</h2>'
        '<p>Een maaltijdbox kun je grotendeels zelf namaken. Kies recepten, zet de ingrediënten op je lijst en laat alles in één keer bezorgen:</p><ul>'
        '<li><a href="/weekbudget/">Weekmenu binnen je budget</a>: je kiest een bedrag en krijgt een menu met boodschappenlijst.</li>'
        '<li><a href="/maaltijden/">Alle complete maaltijden</a> met de prijs per persoon bij elke supermarkt.</li>'
        '<li><a href="/voorraad-bijhouden/">Houd je voorraad bij</a>, zodat je niets dubbel koopt.</li></ul>'
        '<p>Wil je weten of een box past bij je andere vaste lasten? Op onze site Bespaarvriend lees je <a href="https://bespaarvriend.nl/boodschappen/online-bestellen/?bron=boodschappenvergelijk" rel="noopener">wanneer online bestellen voordelig is voor een gezin</a> en <a href="https://bespaarvriend.nl/abonnementen-opzeggen/?bron=boodschappenvergelijk" rel="noopener">hoe je abonnementen opzegt die je niet meer gebruikt</a>.</p>')
    faq = [("Is een maaltijdbox duurder dan zelf boodschappen doen?", f"Meestal wel. Ons goedkope weekmenu kost nu ongeveer {eur(zelf)} per persoon per maaltijd. Een bekende maaltijdbox kost inclusief bezorging ongeveer {eur(b4)} per portie voor 4 personen en {eur(b2)} voor 2 personen."),
           ("Kan ik boodschappen gratis laten bezorgen zonder abonnement?", "Ja. Er is een online supermarkt die altijd gratis bezorgt vanaf € 45, zonder abonnement. Je bestelt in een app. Of ze bij jou komen, hangt af van je postcode."),
           ("Hoe zeg ik een maaltijdbox op?", "Meestal in je account op de website of in de app. Let op de uiterste dag voor de volgende levering. In de eerste 14 dagen na je eerste box kun je zonder reden van het abonnement af."),
           ("Wat is het verschil tussen een streekbox en een maaltijdbox?", "Bij een streekbox draait het om waar het eten vandaan komt en wat er in het seizoen is. Bij een maaltijdbox draait het om de recepten, met afgepaste ingrediënten. Er zijn ook streekboxen met recepten."),
           ("Is streekproduct een beschermde naam?", "Nee, het woord streekproduct is niet wettelijk beschermd. Europese keurmerken zoals BOB en BGA zijn dat wel."),
           ("Is een maaltijdbox geschikt voor één persoon?", "Soms. Een deel van de aanbieders begint pas bij 2 personen. Kook je voor jezelf, dan kun je de tweede portie invriezen of de volgende dag eten.")]
    body += g["faq_html"](faq)
    body += ('<p class="note"><b>Zo hebben we gerekend.</b> Zelf koken: het goedkope weekmenu van vandaag (5 avondmaaltijden voor 4 personen), gedeeld door 20 porties. Maaltijdbox: normale prijs inclusief bezorging, '
        f'gecontroleerd op {CONTROLE}. Prijzen en voorwaarden kunnen veranderen; wat je bij het bestellen ziet, geldt.</p>'
        '<p><b>Bronnen:</b> <a href="https://consument.acm.nl/aankoop-dienst-annuleren/bedenktijd" rel="noopener">ACM: bedenktijd</a> · <a href="https://consument.acm.nl/opzeggen" rel="noopener">ACM: abonnement zelf opzeggen</a> · '
        '<a href="https://www.voedingscentrum.nl/Assets/Uploads/voedingscentrum/Documents/Consumenten/Voedselverspilling/Rapport%20Voedselverspilling%20consumenten%20mei%202026.pdf" rel="noopener">Voedingscentrum: voedselverspilling</a> · '
        '<a href="https://edepot.wur.nl/673123" rel="noopener">Wageningen University: streekproducten</a> · <a href="https://ondernemersplein.overheid.nl/wetten-en-regels/streekproducten-beschermen/" rel="noopener">Ondernemersplein: Europese bescherming</a> · '
        '<a href="https://eat.guide/nl/marley-spoon" rel="noopener">Eat Guide: prijzen maaltijdbox</a> · <a href="https://www.boerschappen.nl/kies-je-box/" rel="noopener">voorwaarden streekbox</a> · <a href="https://picnic.app/nl/" rel="noopener">voorwaarden gratis bezorging</a></p>'
        f'<p class="note">Geschreven door <a href="/over/">Erik Beltman</a>, maker van Boodschappenvergelijk. Prijzen van zelf koken bijgewerkt op {DATUM}. Fout gezien? <a href="/contact/">Laat het weten</a>.</p>')
    desc = f"Maaltijdbox, streekbox of gewone boodschappen aan de deur? Zelf koken kost vanaf {eur(zelf)} per persoon, een box al snel {eur(b4)}. Met rekenhulp en je rechten."
    ld = [cld, g["faq_ld"](faq), {"@context": "https://schema.org", "@type": "Article", "headline": "Boodschappen, streekbox of maaltijdbox laten bezorgen: wat past bij jou?", "description": desc, "url": BASE + PAD,
          "datePublished": "2026-12-31", "dateModified": g["VANDAAG"], "inLanguage": "nl-NL", "author": {"@type": "Person", "name": "Erik Beltman", "url": BASE + "/over/"}, "publisher": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/"}}]
    g["schrijf"](PAD, g["page"](PAD, titel, desc, head, body, ld))
    g["made"].append((PAD, "0.8"))
    print(f"thuisbezorgd: zelf koken {eur(zelf)} per persoon, box {eur(b4)}-{eur(b2)}")
