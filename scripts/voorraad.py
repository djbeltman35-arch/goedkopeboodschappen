# Voorraad bijhouden: uitlegpagina bij de voorraadfunctie op de startpagina (minimumvoorraad, melding bij openen, samen delen).
# Wordt vanuit bouw_paginas.py uitgevoerd (exec), dus page(), crumbs(), schrijf(), PICKED enz. zijn beschikbaar.
# Opzet voor Google en AI-zoekmachines: direct antwoord bovenaan, een feitenblok, echte actuele prijzen, HowTo, FAQ en WebApplication-gegevens.
_EHN = {"kg": "kilo", "l": "liter", "st": "stuk"}
def _vr_goedkoopst(t):
    rows = [(si, p) for si, p in PICKED.get(t, []) if stores[si]["id"] not in BIO_WINKELS and not getattr(p, "bad", False)]
    rows = [r for r in rows if eff(r[1])]
    if len(rows) < 2: return None
    eh = collections.Counter(p[6] for _, p in rows if eff_unit(p)).most_common(1)
    if eh:
        eh = eh[0][0]; met = [r for r in rows if r[1][6] == eh and eff_unit(r[1])]
        if len(met) >= 2:
            si, p = min(met, key=lambda r: eff_unit(r[1]))
            return nm(si), eff_unit(p), _EHN.get(eh, eh), len(rows)
    si, p = min(rows, key=lambda r: eff(r[1]))
    return nm(si), eff(p), "stuk", len(rows)
_vr_rijen, _vr_items = [], []
for _g, _ts in VR_GROEPEN:
    _r = []
    for _t in _ts:
        if _t not in PICKED: continue
        _c = _vr_goedkoopst(_t)
        if not _c: continue
        _r.append((_t, *_c)); _vr_items.append(_t)
    if _r: _vr_rijen.append((_g, _r))
_vr_tab = ('<div class="tblwrap"><table class="ptable"><thead><tr><th>Product</th><th>Nu het goedkoopst</th><th style="text-align:right">Prijs</th></tr></thead><tbody>'
           + "".join(f'<tr><td colspan="3"><b>{_g}</b></td></tr>' + "".join(
               f'<tr><td><a href="/vergelijk/{slug(t)}/">{esc(cap(t))}</a></td><td>{esc(w)}<br><small class="muted">{n} winkels vergeleken</small></td><td class="p" style="white-space:nowrap">{eur(v)}/{e}</td></tr>'
               for t, w, v, e, n in r) for _g, r in _vr_rijen)
           + f'</tbody></table></div><p class="note">Goedkoopste vergelijkbare product per kilo, liter of stuk, inclusief lopende aanbiedingen. Bijgewerkt op {DATUM}. Tik op een product voor alle prijzen per supermarkt.</p>') if _vr_rijen else ""
_vr_faq = [
    ("Hoe houd ik mijn voorraad thuis bij?", f"Open Boodschappenvergelijk.nl, tik onder je boodschappenlijst op 'Mijn voorraad thuis' en vul per product in hoeveel je hebt en hoeveel je minimaal in huis wilt hebben. Met de knoppen − en + houd je het aantal bij. Het is gratis en je hebt geen account nodig."),
    ("Wat gebeurt er als een product onder het minimum komt?", "Dan zie je bovenaan de startpagina meteen een melding 'Bijna op thuis' zodra je de site opent, met welke producten het zijn. Met één tik zet je ze op je boodschappenlijst, met het aantal dat ontbreekt."),
    ("Kan ik de voorraad delen met mijn huisgenoten?", "Ja. Gebruik je 'Samen één lijst', dan delen jullie ook de voorraad. Pakt de een iets en de ander ook, dan telt de site beide wijzigingen mee. Wat jullie aanpassen, zien jullie binnen ongeveer 15 seconden allebei."),
    ("Telt de voorraad vanzelf op als ik boodschappen doe?", "Ja. Vink je een product op je boodschappenlijst af, dan gaat je voorraad met dat aantal omhoog. Vink je het weer uit, dan gaat het er weer af."),
    ("Hoe kies ik een goed minimum?", "Neem wat je gebruikt tot je volgende keer boodschappen doet, plus een kleine reserve. Gebruik je 2 pakken koffie per week en doe je wekelijks boodschappen, dan is een minimum van 2 tot 3 handig. Tel in de eenheid waarin je koopt: pakken, flessen of rollen."),
    ("Waar worden mijn voorraadgegevens bewaard?", "Alleen in de browser op je eigen telefoon of computer. Deel je een lijst met 'Samen één lijst', dan staat de voorraad ook bij die gedeelde lijst, zonder naam of e-mailadres. Na 60 dagen zonder gebruik wordt een gedeelde lijst gewist."),
    ("Kost de voorraadfunctie geld?", f"Nee. Boodschappenvergelijk is gratis, zonder account en zonder reclame. Je vergelijkt de prijzen bij {AANTAL} supermarkten."),
]
_vr_path = "/voorraad-bijhouden/"
ch, cld = crumbs(("Voorraad bijhouden", None))
_vr_head = (ch + '<h1>Voorraad bijhouden: zie meteen wat bijna op is</h1>'
    f'<p class="lead">Met de gratis voorraadfunctie van Boodschappenvergelijk vul je per product in hoeveel je thuis hebt en hoeveel je minimaal in huis wilt hebben. '
    f'Zakt een product onder dat minimum, dan zie je dat meteen bovenaan als je de site opent. Met één tik staat het op je boodschappenlijst, en je ziet bij welke van de {AANTAL} supermarkten het het goedkoopst is.</p>'
    '<p><a class="cta" href="/#voorraad">🏠 Open mijn voorraad</a></p>')
_vr_body = (
    '<div class="panel"><p style="margin:0 0 6px"><b>In het kort</b></p><ul style="margin:0">'
    '<li><b>Wat:</b> een voorraadlijst voor thuis met een minimum per product en een melding als iets bijna op is.</li>'
    '<li><b>Kosten:</b> gratis, zonder account en zonder reclame.</li>'
    '<li><b>Samen:</b> te delen met je huisgenoten via <a href="/#lijst">Samen één lijst</a>.</li>'
    f'<li><b>Boodschappen:</b> wat bijna op is, zet je in één tik op je lijst, met de prijzen van {AANTAL} supermarkten erbij.</li>'
    '<li><b>Werkt op:</b> telefoon, tablet en computer. Je kunt de site als app op je beginscherm zetten.</li></ul></div>'
    '<h2>Zo werkt het</h2><ol>'
    '<li>Ga naar <a href="/#voorraad">Mijn voorraad thuis</a>, onder je boodschappenlijst.</li>'
    '<li>Vul een product in, hoeveel je nu hebt en je minimum. Bijvoorbeeld: toiletpapier, nu 1 pak, minimaal 2.</li>'
    '<li>Gebruik je iets, tik dan op <b>−</b>. Haal je iets in huis, tik dan op <b>+</b>.</li>'
    '<li>Komt een product onder het minimum, dan zie je bovenaan de site <b>⚠️ Bijna op thuis</b>.</li>'
    '<li>Tik op <b>Zet op mijn lijst</b>. Het product komt op je boodschappenlijst, met het aantal dat ontbreekt.</li>'
    '<li>Vink je het in de winkel af, dan telt je voorraad vanzelf weer op.</li></ol>'
    '<h2>Samen met je huisgenoten</h2>'
    '<p>Doe je de boodschappen samen? Start <a href="/#lijst">Samen één lijst</a> en stuur de link naar je partner of huisgenoot. Jullie delen dan de boodschappenlijst én de voorraad. '
    'Pakt de een het laatste pak koffie, dan ziet de ander de melding ook. Tikken jullie allebei op −, dan telt de site beide mee. Een account is niet nodig.</p>'
    '<h2>Waarom een voorraad bijhouden geld bespaart</h2><ul>'
    '<li><b>Je koopt niets dubbel.</b> Je ziet in de winkel wat je nog hebt, ook als je huisgenoot het al gekocht heeft.</li>'
    '<li><b>Je vult aan als het in de aanbieding is.</b> Houdbare producten kun je kopen als ze afgeprijsd zijn. Kijk welke <a href="/aanbiedingen/">aanbiedingen er deze week zijn</a>.</li>'
    '<li><b>Minder extra ritjes.</b> Een vergeten pak wasmiddel betekent vaak nog een keer naar de winkel, en dan koop je meestal meer dan dat ene product.</li>'
    '<li><b>Je kiest de goedkoopste winkel.</b> Zet je alles wat bijna op is in één keer op je lijst, dan zie je welke supermarkt voor het totaal het goedkoopst is. Zie ook <a href="/goedkoopste-supermarkt/">de goedkoopste supermarkt van deze maand</a>.</li>'
    '<li><b>Minder weggooien.</b> Je koopt alleen wat nodig is. Lees ook <a href="/kennisbank/tht-en-tgt/">het verschil tussen THT en TGT</a>.</li></ul>'
    + (f'<h2>Wat zet je op voorraad? Prijzen van vandaag</h2><p>Vooral producten die lang goed blijven en die je vaak gebruikt. Dit zijn ze, met de supermarkt waar ze vandaag per kilo, liter of stuk het goedkoopst zijn:</p>{_vr_tab}' if _vr_tab else "")
    + '<h2>Hoe kies je een goed minimum?</h2>'
    '<p>Neem wat je gebruikt tot je volgende keer boodschappen doet, plus een kleine reserve. Een paar voorbeelden voor een gezin dat één keer per week boodschappen doet:</p>'
    '<div class="tblwrap"><table class="ptable"><thead><tr><th>Product</th><th>Verbruik per week</th><th>Goed minimum</th></tr></thead><tbody>'
    '<tr><td>Toiletpapier (pak van 8 rollen)</td><td>ongeveer 1 pak</td><td>2 pakken</td></tr>'
    '<tr><td>Koffiebonen (500 gram)</td><td>1 pak</td><td>2 pakken</td></tr>'
    '<tr><td>Vaatwastabletten (doos van 40)</td><td>ongeveer een kwart doos</td><td>1 doos</td></tr>'
    '<tr><td>Pasta (500 gram)</td><td>1 à 2 pakken</td><td>3 pakken</td></tr></tbody></table></div>'
    '<p class="note">Tel in de eenheid waarin je koopt, dus in pakken, flessen of dozen. Dan zet de site het juiste aantal op je lijst.</p>'
    '<h2>Laten bezorgen?</h2><p>Bestel je online, dan is het handig om alles wat bijna op is in één bestelling te doen: zo haal je sneller het minimumbedrag en betaal je maar één keer bezorgkosten. '
    '<a href="/online-boodschappen/">Vergelijk de online supermarkten: bezorgkosten, abonnementen, Picnic en Crisp</a>.</p>'
    '<h2>Privacy</h2><p>Je voorraad staat alleen in de browser op je eigen apparaat. Deel je hem via Samen één lijst, dan staat hij ook bij die gedeelde lijst, zonder naam, e-mailadres of account. '
    '<a href="/privacy/">Lees de privacyverklaring</a>.</p>'
    + faq_html(_vr_faq)
    + '<h2>Meer handige functies</h2><ul class="links"><li><a href="/kassabon-scannen/">Kassabon scannen en vergelijken</a></li><li><a href="/online-boodschappen/">Online supermarkten vergelijken</a></li>'
    '<li><a href="/kennisbank/voorraadkast/">Een slimme voorraadkast: zo bespaar je zonder te hamsteren</a></li><li><a href="/besparen/">Besparen op boodschappen</a></li><li><a href="/aanbiedingen/">Aanbiedingen van deze week</a></li></ul>'
    '<a class="cta" href="/#voorraad">Begin met je voorraad</a>')
_vr_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Voorraad bijhouden – Boodschappenvergelijk", "url": BASE + _vr_path,
           "applicationCategory": "LifestyleApplication", "operatingSystem": "Alle (werkt in de browser, ook als app op je beginscherm)", "inLanguage": "nl-NL", "isAccessibleForFree": True,
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
           "featureList": ["Minimumvoorraad per product", "Melding bij openen als iets onder het minimum komt", "In één tik op de boodschappenlijst met het ontbrekende aantal",
                           "Voorraad telt op bij afvinken", "Delen met huisgenoten via Samen één lijst", f"Prijzen vergelijken bij {AANTAL} supermarkten", "Geen account nodig"],
           "publisher": {"@type": "Organization", "name": "Boodschappenvergelijk", "url": BASE + "/"}, "author": {"@type": "Person", "name": "Erik Beltman"},
           "datePublished": "2026-12-14", "dateModified": VANDAAG}
_vr_howto = {"@context": "https://schema.org", "@type": "HowTo", "name": "Je voorraad thuis bijhouden met een minimum", "totalTime": "PT2M",
             "step": [{"@type": "HowToStep", "position": i + 1, "text": s} for i, s in enumerate([
                 "Open 'Mijn voorraad thuis' onder je boodschappenlijst op Boodschappenvergelijk.nl.",
                 "Vul per product in hoeveel je hebt en hoeveel je minimaal in huis wilt hebben.",
                 "Houd het aantal bij met − en +.",
                 "Komt een product onder het minimum, dan zie je bij het openen van de site de melding 'Bijna op thuis'.",
                 "Tik op 'Zet op mijn lijst' om het ontbrekende aantal op je boodschappenlijst te zetten."])]}
if _vr_items: _vr_app["about"] = [{"@type": "Thing", "name": cap(t), "url": f"{BASE}/vergelijk/{slug(t)}/"} for t in _vr_items[:12]]
schrijf(_vr_path, page(_vr_path, "Voorraad bijhouden thuis: zie wat bijna op is (gratis)",
    "Houd je voorraad thuis bij met een minimum per product. Bijna op? Dan zie je het meteen en zet je het in één tik op je lijst. Gratis, ook samen met je huisgenoten.",
    _vr_head, _vr_body, [cld, _vr_app, _vr_howto, faq_ld(_vr_faq)], og_title="Voorraad bijhouden: zie meteen wat bijna op is"))
made.append((_vr_path, "0.8"))
VR_SLUGS = {slug(t) for t in _vr_items}
print("voorraad-bijhouden:", len(_vr_items), "producten")
