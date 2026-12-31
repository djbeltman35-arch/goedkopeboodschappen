# Boodschappenvergelijk

Gratis boodschappenvergelijker: https://boodschappenvergelijk.nl/

## Hoe het werkt

- **Elke ochtend** (GitHub Action "Prijzen ophalen", `ophalen/ophalen.mjs`) worden de aanbiedingen opgehaald van
  Albert Heijn, Jumbo, Lidl, Aldi, PLUS, Dirk, DekaMarkt, Hoogvliet en Poiesz, plus het Aldi-assortiment.
  Resultaat in `data/`: `aanbiedingen.json`, `aldi.json` en `status.json` (aantallen en fouten per winkel).
  Daarna houdt `scripts/actiehistorie.py` in `data/actiehistorie.json` bij hoe vaak elk product in de aanbieding was
  (te zien bij elke actie: "De afgelopen 3 weken niet in de aanbieding", "Vaak in de aanbieding: 5 van de 8 weken").
  Faalt een winkel, dan blijven de vorige acties van die winkel staan.
- **Netlify bouwt de site** bij elke wijziging op `main` (dus ook na de dagelijkse prijzen-commit) met `scripts/build.sh`:
  1. de nieuwste gewone prijzen uit de open dataset van [Checkjebon](https://github.com/supermarkt/checkjebon) (`scripts/prep.py`),
  2. alle pagina's (`scripts/bouw_paginas.py`): de app, productvergelijkingen, categorieën, aanbiedingen per winkel,
     supermarktpagina's, "AH of Jumbo?"-vergelijkingen, de goedkoopste supermarkt, over, privacy, sitemap en robots.txt.
- De app zelf staat in `site/index.html`, de gedeelde stijl in `site/stijl.css`. Productlijst per categorie: `scripts/cats.json`.

Handmatig prijzen ophalen: tab Actions > Prijzen ophalen > Run workflow. Lokaal bouwen: `bash scripts/build.sh`.

## Bezoekersstatistieken

Via [GoatCounter](https://goedkopeboodschappen.goatcounter.com/), zonder cookies. Naast paginabezoeken worden deze
gebeurtenissen geteld: `zoek/…` (zoekopdrachten), `lijst/…` (op de lijst gezet), `naar/<winkel>` (doorklik naar een
supermarkt), `aanbiedingen/<winkel>`, `weergave/…`, `deel`, `print` en `winkels/<aantal>`.

## Advertenties

Sinds 31 december 2026 staan er partnerlinks op de site (Awin 102995, in opdracht van Erik): een blok op de startpagina en op `/online-boodschappen/`, en de bestellink bij de bezorgschatting in de lijst.
Zet er altijd "Advertentie" bij en gebruik `rel="sponsored"`. De volgorde in de vergelijking is niet te koop. Schrijf dus nergens meer dat supermarkten ons niet betalen of dat er geen reclame is.

## Verdeling met Bespaarvriend (sites versterken elkaar)

- Boodschappenvergelijk: alles met prijzen. "Wat kost het?": `/online-boodschappen/` (bezorgkosten) en `/boodschappen-thuisbezorgd/` (maaltijdbox, streekbox, rekenhulp; `scripts/thuisbezorgd.py`).
- Bespaarvriend: het huishoudboekje. "Past het bij mijn gezin?": `/boodschappen/` en `/boodschappen/online-bestellen/`. Daar geen tweede maaltijdboxgids maken, maar hierheen linken.
- Zelfde drie partners, eigen teksten en eigen clickref (`boodschappenvergelijk-...` en `bespaarvriend-...`).

## Welke pagina's in Google staan
Sinds 27 december 2026 staan alleen de sterke pagina's in Google (zie `scripts/google_selectie.py`). De keuze staat in
`data/google-selectie.json`. Nieuwe product-, maaltijd- en plaatspagina's staan standaard uit. Maak ze niet in grote aantallen bij.
