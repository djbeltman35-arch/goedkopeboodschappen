#!/usr/bin/env bash
# Bouwt de complete site in één map (standaard public/). Draait op Netlify bij elke wijziging op GitHub
# (ook de dagelijkse prijzen-commit), en lokaal met: bash scripts/build.sh
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=${1:-public}
rm -rf "$OUT"; mkdir -p "$OUT/data"

# 0. Lidl-prijzen van kassabonnen die bezoekers hebben ingestuurd (netlify/functions/lidl-bon.mjs). Lukt het niet, dan zonder.
curl -fsSL --max-time 30 -o data/lidl-bonnen.json https://boodschappenvergelijk.nl/api/lidl-bon || echo "Lidl-bonnen niet opgehaald"

# 1. Gewone prijzen: de nieuwste open dataset van Checkjebon. Lukt downloaden niet, dan de vorige versie uit site/.
if curl -fsSL --max-time 120 -o /tmp/supermarkets.json https://raw.githubusercontent.com/supermarkt/checkjebon/main/data/supermarkets.json \
   && python3 scripts/eigen_prijzen.py /tmp/supermarkets.json \
   && python3 scripts/prep.py /tmp/supermarkets.json "$OUT/producten.json"; then
  echo "Checkjebon-prijzen van vandaag gebruikt"
else
  echo "Checkjebon niet bereikbaar, vorige prijzen gebruikt"; cp site/producten.json "$OUT/producten.json"
fi

# 2. Vaste bestanden en de dagelijkse data (aanbiedingen, Aldi, status)
cp site/llms.txt "$OUT"/ && cp -r site/icons site/deel site/fout.js site/woordfilter.mjs site/maaltijden-img site/maaltijden-foto site/media site/favicon.ico site/geblokkeerd.html site/manifest.webmanifest site/stijl.css site/fonts site/sw.js site/google2c5158ed8322f460.html site/a120d17eeccff77c778d735d4429aac0.txt "$OUT"/
cp data/aanbiedingen.json data/aldi.json data/status.json "$OUT/data/"
[ -d data/social ] && cp -r data/social "$OUT/data/"

# Service worker een unieke versie per build: browsers zien dan dat er een update is en halen alles vers op.
sed -i "s/__BOUW__/$(date +%Y%m%d%H%M%S)/" "$OUT/sw.js"

# 3. Alle pagina's
python3 scripts/bouw_paginas.py "$OUT"
# Links naar noindex-pagina's nofollow: Google crawlt dan vooral de pagina's die in Google horen
python3 scripts/nofollow_noindex.py "$OUT"
# Alleen de sterke pagina's in Google; de rest blijft voor bezoekers en Bing (data/google-selectie.json)
python3 scripts/google_selectie.py "$OUT"
# Installeerbalk en vaste home/terug-knoppen op alle pagina's
python3 scripts/installeerknop.py "$OUT"
# Het Bespaarvriend-netwerk: gedeelde maker/uitgever, inhoudelijke links naar de andere sites, footerlink
python3 netwerk/netwerk.py "$OUT" boodschappen
# netwerk.css (< 1 KB) direct in de pagina: een los stijlbestand blokkeert het tekenen (Lighthouse render-blocking)
python3 netwerk/inline.py "$OUT"
echo "klaar: $(find "$OUT" -type f | wc -l) bestanden in $OUT"

# Snelheid: stijlblad verkleinen (commentaar en overbodige spaties weg)
python3 - "$OUT/stijl.css" <<'PY'
import re, sys
p = sys.argv[1]; s = open(p).read()
s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
s = re.sub(r"\s+", " ", s)
s = re.sub(r"\s*([{};,>])\s*", r"\1", s)
s = re.sub(r";}", "}", s)
open(p, "w").write(s.strip())
PY
