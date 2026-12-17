#!/usr/bin/env python3
"""Het Bespaarvriend-netwerk: de sites van Erik Beltman als één samenhangend geheel voor Google.

Draait bij het bouwen op de map die gepubliceerd wordt (na de andere stappen):
    python3 netwerk/netwerk.py <publicatiemap> <site>

Wat het doet, per gebouwde HTML-pagina:
1. Eén gedeelde identiteit (structured data): elke site verwijst naar dezelfde maker (Erik Beltman,
   https://bespaarvriend.nl/over/#erik) en dezelfde uitgever (Bespaarvriend, https://bespaarvriend.nl/#organisatie).
   Zo ziet Google alle sites als werk van één bekende maker in plaats van losse, anonieme sites (E-E-A-T).
2. Inhoudelijke links in context: onder pagina's met een onderwerp dat aansluit op een andere site komt een
   klein blok "Ook handig bij dit onderwerp" met 1 tot 3 links naar de exacte pagina die verder helpt
   (bijv. vliegen vanaf Weeze -> tanken in Duitsland + milieusticker Duitsland). Geen vaste lijst op elke
   pagina, geen keyword-ankers die steeds hetzelfde zijn: dat ziet Google als linkruil en negeert of bestraft het.
3. Eén merknaam-link in de footer naar de netwerkpagina https://bespaarvriend.nl/netwerk/.

Dit bestand is in alle repo's gelijk. Wijzig het op één plek en kopieer het naar de andere repo's.
"""
import hashlib, json, pathlib, re, sys

BV = 'https://bespaarvriend.nl'
ERIK_ID = BV + '/over/#erik'
ORG_ID = BV + '/#organisatie'
HUB = BV + '/netwerk/'

# ---------- Verhuisd naar bespaarvriend.nl (nov 2026): oude host -> submap ----------
VERHUISD = {
    'goedkopertanken.netlify.app': 'tanken', 'tankgoedkoper.netlify.app': 'tanken',
    'vluchtwijzer.netlify.app': 'vliegtickets',
    'vakantietoppers.netlify.app': 'vakantie', 'vakantiewijzer.netlify.app': 'vakantie',
    'salderingscheck-nl.netlify.app': 'salderingscheck',
}


def verhuis_links(t):
    """Vervangt adressen van verhuisde sites door hun nieuwe adres op bespaarvriend.nl (geen 301-omweg)."""
    for host, sub in VERHUISD.items():
        t = re.sub(r'https?://' + re.escape(host) + r'(?=/|"|\'|\s|<|\)|$)/?', BV + '/' + sub + '/', t)
    return t


# ---------- De sites in het netwerk ----------
SITES = {
    'bespaarvriend':   {'naam': 'Bespaarvriend', 'url': BV, 'over': '/over/',
                        'wat': 'Besparen op vaste lasten: energie, zorgverzekering, toeslagen, hypotheek en meer, met een uitgebreide kennisbank.'},
    'boodschappen':    {'naam': 'Boodschappenvergelijk.nl', 'url': 'https://boodschappenvergelijk.nl', 'over': '/over/',
                        'wat': 'Supermarktprijzen vergelijken: zie per boodschappenlijst welke supermarkt het goedkoopst is, plus alle aanbiedingen.'},
    'stroomwekker':    {'naam': 'Stroomwekker', 'url': 'https://stroomwekker.eu', 'over': '/over/',
                        'wat': 'Voor een dynamisch energiecontract: de stroomprijs per kwartier, berichten bij lage prijzen en apparaten die vanzelf schakelen.'},
    'salderingscheck': {'naam': 'Salderingscheck', 'url': BV + '/salderingscheck', 'over': '/over/',
                        'wat': 'Bereken wat het einde van de salderingsregeling in 2027 jou kost en of een thuisbatterij zich terugverdient.'},
    'tankwijzer':      {'naam': 'Tankwijzer', 'url': BV + '/tanken', 'over': '/gids/over.html',
                        'wat': 'Brandstofprijzen in Nederland, Duitsland en België vergelijken: waar tank je over de grens het goedkoopst?'},
    'euroroadrules':   {'naam': 'EuroRoadRules', 'url': 'https://euroroadrules.eu', 'over': '/nl/over-euroroadrules/',
                        'wat': 'Vignetten, tol en milieuzones in heel Europa, met een reiskosten- en tolcalculator voor je route.'},
    'vluchtwijzer':    {'naam': 'Vluchtwijzer', 'url': BV + '/vliegtickets', 'over': '/gids/',
                        'wat': 'Vliegtickets vergelijken vanaf meerdere vliegvelden tegelijk, ook vanaf Weeze, Düsseldorf en Brussel.'},
    'vakantiewijzer':  {'naam': 'Vakantiewijzer', 'url': BV + '/vakantie', 'over': '/gids/',
                        'wat': 'Pakketreizen, all-inclusive, vakantieparken en campings vergelijken bij Nederlandse aanbieders.'},
    'elektrovergelijk': {'naam': 'Elektrovergelijk', 'url': 'https://elektrovergelijk-nl.netlify.app', 'over': '/over/',
                        'wat': 'Witgoed en elektronica vergelijken bij Nederlandse webwinkels, inclusief verzendkosten.'},
    'bonnenboek':      {'naam': 'Bonnenboek', 'url': 'https://bonnenboek.netlify.app', 'over': None,
                        'wat': 'Scan je kassabonnen en zie per maand hoeveel je uitgeeft aan boodschappen en tanken, samen met je huishouden.'},
    'alles-op-orde':   {'naam': 'Alles op orde', 'url': 'https://allesoporde.netlify.app', 'over': None,
                        'wat': 'Al je vaste lasten en inkomsten op een rij, met de einddata van je contracten, zodat je weet wanneer je kunt overstappen.'},
    'p2000':           {'naam': 'P2000 Luisteren', 'url': 'https://p2000-luisteren.netlify.app', 'over': '/over/',
                        'wat': 'Live P2000-meldingen van brandweer, ambulance en politie in jouw regio, hardop voorgelezen en met straatbeeld van de plek.'},
    'foutcodezoeker':  {'naam': 'Foutcodezoeker', 'url': 'https://foutcodezoeker.nl', 'over': '/over-foutcodezoeker.html',
                        'wat': 'Foutcodes en storingen van witgoed, cv-ketels, warmtepompen, e-bikes en meer zelf oplossen, per merk en model.'},
}

# ---------- Doelpagina's (altijd de exacte pagina, nooit een zoekpagina) ----------
# sleutel: (site, pad, [ankervarianten], korte uitleg)
D = {
    'bv-energie':      ('bespaarvriend', '/energiecontract-vergelijken/', ['Energiecontracten vergelijken', 'Een goedkoper energiecontract vinden', 'Vast, variabel of dynamisch contract kiezen'], 'uitleg en vergelijkers op één pagina'),
    'bv-rekening':     ('bespaarvriend', '/energierekening-verlagen/', ['Je energierekening verlagen', 'Zo verlaag je je energierekening', 'Besparen op stroom en gas'], 'in 4 stappen'),
    'bv-salderen':     ('bespaarvriend', '/salderen-2027/', ['Wat verandert er als salderen stopt?', 'Salderen stopt in 2027: wat nu?', 'Einde salderen uitgelegd'], 'alle gevolgen op een rij'),
    'bv-isde':         ('bespaarvriend', '/isde-subsidie/', ['ISDE-subsidie 2027', 'Subsidie voor een warmtepomp (ISDE)', 'ISDE-subsidie aanvragen'], 'bedragen en voorwaarden'),
    'bv-boodschappen': ('bespaarvriend', '/goedkoop-boodschappen-doen/', ['Goedkoop boodschappen doen: tips', 'Zo bespaar je op boodschappen', 'Minder uitgeven aan boodschappen'], 'praktische tips'),
    'bv-vastelasten':  ('bespaarvriend', '/vaste-lasten-besparen/', ['Besparen op je vaste lasten', 'Vaste lasten verlagen in 2027', 'Elke maand meer overhouden'], 'per post uitgezocht'),
    'bv-auto':         ('bespaarvriend', '/autokosten-per-maand/', ['Wat kost een auto per maand?', 'Je autokosten per maand berekenen', 'Besparen op je autokosten'], 'alle kosten op een rij'),
    'bv-autoverz':     ('bespaarvriend', '/autoverzekering-besparen/', ['Besparen op je autoverzekering', 'Goedkoper je auto verzekeren', 'WA, beperkt casco of allrisk?'], 'uitleg per leeftijd auto'),
    'bv-autovgl':      ('bespaarvriend', '/autoverzekering-vergelijken/', ['Autoverzekering vergelijken', 'Autoverzekeringen vergelijken op kenteken', 'Je autoverzekering vergelijken'], 'premies naast elkaar'),
    'bv-reisverz':     ('bespaarvriend', '/reisverzekering-doorlopend-of-kortlopend/', ['Doorlopende of kortlopende reisverzekering?', 'Welke reisverzekering heb je nodig?', 'Reisverzekering vergelijken'], 'wat past bij jouw reizen'),
    'bv-vliegen':      ('bespaarvriend', '/goedkoop-vliegen/', ['Tips voor goedkoop vliegen', 'Zo vlieg je goedkoper', 'Goedkoop vliegen: waar let je op?'], 'tips en vergelijkers'),
    'bv-eb':           ('bespaarvriend', '/energie/energiebelasting/', ['Energiebelasting 2027 uitgelegd', 'Wat is energiebelasting?', 'Hoeveel energiebelasting betaal je?'], 'uitleg met voorbeeld'),
    'bv-netbeheer':    ('bespaarvriend', '/energie/netbeheerkosten/', ['Netbeheerkosten uitgelegd', 'Wat zijn netbeheerkosten?', 'Waarom betaal je netbeheerkosten?'], 'uitleg met voorbeeld'),
    'bv-vastrecht':    ('bespaarvriend', '/energie/vastrecht/', ['Wat is vastrecht?', 'Vastrecht op je energierekening', 'Vaste leveringskosten uitgelegd'], 'uitleg met voorbeeld'),
    'bv-contracttype': ('bespaarvriend', '/energie/vast-variabel-dynamisch-contract/', ['Vast, variabel of dynamisch: het verschil', 'Welk energiecontract past bij jou?', 'Vast of variabel energiecontract?'], 'de verschillen op een rij'),
    'bv-noodfonds':    ('bespaarvriend', '/noodfonds-energie/', ['Noodfonds Energie 2027', 'Hulp bij een hoge energierekening', 'Steun van het Noodfonds Energie'], 'bereken je steun'),
    'bv-isoleren':     ('bespaarvriend', '/isoleren/', ['Huis isoleren: wat levert het op?', 'Isoleren en subsidie in 2027', 'Welke isolatie loont het meest?'], 'besparing en subsidie per maatregel'),
    'bv-kachel':       ('bespaarvriend', '/houtkachel-stoken/', ['Houtkachel: bespaar je echt?', 'Stoken met hout: kosten en regels', 'Houtkachel of pelletkachel?'], 'eerlijke voor- en nadelen'),
    'bv-zon':          ('bespaarvriend', '/zonnepanelen/', ['Lonen zonnepanelen nog na 2027?', 'Zonnepanelen zonder salderen', 'Terugverdientijd van zonnepanelen'], 'met rekenvoorbeeld'),
    'bv-wp':           ('bespaarvriend', '/warmtepomp/', ['Warmtepomp: kosten en subsidie', 'Hybride of volledige warmtepomp?', 'Wat kost een warmtepomp in 2027?'], 'kosten, subsidie en besparing'),
    'bv-woonverz':     ('bespaarvriend', '/woonverzekering/', ['Is waterschade verzekerd?', 'Inboedel- en opstalverzekering uitgelegd', 'Wat dekt je inboedelverzekering?'], 'het verschil en besparen'),
    'bv-feest':        ('bespaarvriend', '/feestdagen-besparen/', ['Goedkoop de feestdagen door', 'Besparen in december', 'Een decemberbudget maken'], 'budget en tips'),
    'bv-regelingen':   ('bespaarvriend', '/regelingencheck/', ['Waar heb jij recht op?', 'Check je toeslagen en regelingen', 'Regelingencheck 2027'], 'in een paar minuten, gratis'),
    'bv-student':      ('bespaarvriend', '/besparen-student/', ['Besparen als student', 'Studiefinanciering en toeslagen', 'Rondkomen als student'], 'bedragen en tips'),
    'bv-aow':          ('bespaarvriend', '/besparen-aow/', ['Besparen met AOW', 'Regelingen voor AOW\'ers', 'Toeslagen en hulp na je AOW-leeftijd'], 'alle regelingen op een rij'),
    'bv-huishouden':   ('bespaarvriend', '/wat-kost-een-huishouden/', ['Wat kost een huishouden per maand?', 'Je maandbudget berekenen', 'Normale uitgaven per maand'], 'rekenhulp'),
    'bv-abonnement':   ('bespaarvriend', '/abonnementen-opzeggen/', ['Abonnementen opzeggen', 'Zo stop je makkelijk met een abonnement', 'Je rechten bij opzeggen'], 'stap voor stap'),
    'bv-internetalg':  ('bespaarvriend', '/internet-en-mobiel/', ['Besparen op internet en mobiel', 'Goedkoper internet en tv', 'Overstappen van internetaanbieder'], 'opzeggen en overstappen'),
    'bv-elektronica':  ('elektrovergelijk', '/', ['Prijzen van witgoed en elektronica vergelijken', 'Nieuw apparaat nodig? Vergelijk prijzen', 'Witgoed en elektronica vergelijken'], 'bij Nederlandse webshops, ook met verzendkosten'),
    'bv-refurb':       ('bespaarvriend', '/refurbished-telefoon-kopen/', ['Refurbished telefoon kopen', 'Een refurbished smartphone: waar let je op?', 'Goedkoper aan een telefoon komen'], 'waar je op let'),
    'bv-internet':     ('bespaarvriend', '/sim-only-overstappen/', ['Overstappen naar sim-only', 'Goedkoper bellen met sim-only', 'Sim-only vergelijken'], 'uitleg en vergelijker'),
    'sw-vandaag':      ('stroomwekker', '/stroomprijs-vandaag/', ['De stroomprijs van vandaag per kwartier', 'Stroomprijs vandaag', 'Wanneer is stroom vandaag het goedkoopst?'], 'live, per kwartier'),
    'sw-dynamisch':    ('stroomwekker', '/gids/dynamisch-energiecontract/', ['Hoe werkt een dynamisch energiecontract?', 'Dynamisch energiecontract uitgelegd', 'Is een dynamisch contract iets voor jou?'], 'helder uitgelegd'),
    'sw-batterij':     ('stroomwekker', '/gids/thuisbatterij-dynamisch-contract/', ['Thuisbatterij slim laden met een dynamisch contract', 'Wanneer laadt je thuisbatterij het beste?', 'Thuisbatterij en dynamische stroomprijzen'], 'laden en ontladen op het goede moment'),
    'sw-negatief':     ('stroomwekker', '/gids/negatieve-stroomprijs/', ['Wat doe je bij een negatieve stroomprijs?', 'Negatieve stroomprijs uitgelegd', 'Zonnepanelen uit bij negatieve prijzen?'], 'en wanneer je panelen uit moeten'),
    'sw-wasmachine':   ('stroomwekker', '/gids/wasmachine-slim-aansturen/', ['Je wasmachine laten draaien als stroom goedkoop is', 'Wasmachine slim aansturen', 'Wassen op het goedkoopste moment'], 'met een slimme stekker'),
    'sw-gas':          ('stroomwekker', '/gasprijs-vandaag/', ['De gasprijs van vandaag', 'Gasprijs vandaag', 'Actuele gasprijs'], 'dagelijks bijgewerkt'),
    'sw-home':         ('stroomwekker', '/', ['Apparaten vanzelf laten schakelen bij een lage stroomprijs', 'Stroomwekker: slim schakelen bij een dynamisch contract', 'Automatisch schakelen op goedkope stroom'], 'gratis'),
    'sc-home':         ('salderingscheck', '/', ['Bereken wat het einde van salderen jou kost', 'Salderingscheck: wat kost het jou vanaf 2027?', 'Reken het uit voor jouw zonnepanelen'], 'gratis rekenhulp'),
    'sc-batterij':     ('salderingscheck', '/thuisbatterij-terugverdientijd/', ['Verdient een thuisbatterij zich terug?', 'Terugverdientijd van een thuisbatterij', 'Thuisbatterij: wel of niet doen?'], 'met een rekenvoorbeeld'),
    'sc-terug':        ('salderingscheck', '/terugleverkosten-2027/', ['Terugleverkosten in 2027', 'Wat kost terugleveren per energiebedrijf?', 'Terugleverkosten uitgelegd'], 'per energiebedrijf'),
    'tw-home':         ('tankwijzer', '/', ['Brandstofprijzen over de grens vergelijken', 'Waar tank je het goedkoopst over de grens?', 'Tankprijzen NL, Duitsland en België'], 'actuele prijzen'),
    'tw-de':           ('tankwijzer', '/gids/tanken-in-duitsland.html', ['Tanken in Duitsland: zoveel bespaar je', 'Goedkoper tanken in Duitsland', 'Is tanken in Duitsland goedkoper?'], 'prijzen en grensplaatsen'),
    'tw-be':           ('tankwijzer', '/gids/tanken-in-belgie.html', ['Tanken in België: zoveel bespaar je', 'Goedkoper tanken in België', 'Is tanken in België goedkoper?'], 'prijzen en grensplaatsen'),
    'tw-tips':         ('tankwijzer', '/gids/goedkoop-tanken-tips.html', ['Tips om goedkoper te tanken', 'Zo tank je goedkoper', 'Besparen op brandstof'], 'ook zonder over de grens te rijden'),
    'er-vignet':       ('euroroadrules', '/nl/welke-vignetten-heb-je-nodig/', ['Welke vignetten heb je nodig?', 'Vignetten per land op een rij', 'Vignet nodig voor je route?'], 'per land en voertuig'),
    'er-tol':          ('euroroadrules', '/nl/reiskosten-en-tol-berekenen/', ['Reiskosten en tol voor je route berekenen', 'Tolkosten berekenen', 'Wat kost je autoreis inclusief tol?'], 'brandstof, tol en vignetten samen'),
    'er-vertrek':      ('euroroadrules', '/nl/voor-vertrek/', ['Checklist voor je autovakantie', 'Wat regel je voor vertrek met de auto?', 'Met de auto op vakantie: voorbereiding'], 'wat je moet regelen'),
    'er-camper':       ('euroroadrules', '/nl/camper-caravan-en-motor/', ['Regels voor camper, caravan en motor', 'Met de caravan of camper naar het buitenland', 'Tol en vignet voor camper en caravan'], 'per land'),
    'vw-home':         ('vluchtwijzer', '/', ['Vliegtickets vergelijken vanaf meerdere vliegvelden', 'Vind de goedkoopste vlucht', 'Vluchten vergelijken'], 'ook vanaf Duitse en Belgische vliegvelden'),
    'vw-tips':         ('vluchtwijzer', '/gids/goedkope-vliegtickets-tips.html', ['Tips voor goedkope vliegtickets', 'Zo boek je een goedkope vlucht', 'Wanneer zijn vliegtickets het goedkoopst?'], 'praktische tips'),
    'vw-vliegveld':    ('vluchtwijzer', '/gids/welk-vliegveld-kiezen.html', ['Welk vliegveld is het goedkoopst?', 'Vanaf welk vliegveld vlieg je goedkoop?', 'Vliegvelden vergeleken'], 'ook net over de grens'),
    'vk-home':         ('vakantiewijzer', '/', ['Pakketreizen en all-inclusive vergelijken', 'Vakanties vergelijken', 'Vind een goedkope vakantie'], 'bij Nederlandse aanbieders'),
    'vk-tips':         ('vakantiewijzer', '/gids/goedkoop-op-vakantie-tips.html', ['Tips om goedkoop op vakantie te gaan', 'Zo ga je goedkoper op vakantie', 'Besparen op je vakantie'], 'praktische tips'),
    'vk-camping':      ('vakantiewijzer', '/gids/acsi-campingcard.html', ['Goedkoper kamperen met de ACSI CampingCard', 'ACSI CampingCard: is het de moeite?', 'Korting op campings buiten het seizoen'], 'wanneer het loont'),
    'vk-school':       ('vakantiewijzer', '/gids/schoolvakanties-2026-2027.html', ['Schoolvakanties 2026-2027', 'Wanneer zijn de schoolvakanties?', 'Data van de schoolvakanties'], 'per regio'),
    'gb-home':         ('boodschappen', '/', ['Supermarktprijzen vergelijken', 'Welke supermarkt is het goedkoopst voor jouw lijstje?', 'Boodschappen vergelijken per supermarkt'], 'met je eigen boodschappenlijst'),
    'gb-goedkoopst':   ('boodschappen', '/goedkoopste-supermarkt/', ['Wat is de goedkoopste supermarkt?', 'De goedkoopste supermarkt van Nederland', 'Supermarkten vergeleken op prijs'], 'op basis van echte prijzen'),
    'gb-besparen':     ('boodschappen', '/besparen/', ['Besparen op boodschappen', 'Zo geef je minder uit in de supermarkt', 'Bespaartips voor de supermarkt'], 'met voorbeelden'),
    'fz-home':         ('foutcodezoeker', '/', ['Storing of foutcode zelf oplossen', 'Foutcode opzoeken per merk', 'Apparaat kapot? Eerst zelf proberen'], 'per merk en model'),
    'fz-was':          ('foutcodezoeker', '/wasmachines.html', ['Foutcodes van wasmachines per merk', 'Wasmachine storing zelf oplossen', 'Wasmachine geeft een foutcode?'], 'per merk'),
    'fz-wp':           ('foutcodezoeker', '/warmtepompen.html', ['Storingen van warmtepompen oplossen', 'Warmtepomp foutcodes per merk', 'Warmtepomp doet het niet?'], 'per merk'),
    'fz-zon':          ('foutcodezoeker', '/zonnepanelen.html', ['Storingen aan zonnepanelen en omvormers', 'Omvormer geeft een foutmelding?', 'Zonnepanelen leveren minder op?'], 'zelf controleren'),
    'fz-laad':         ('foutcodezoeker', '/laadpalen.html', ['Storingen aan laadpalen oplossen', 'Laadpaal laadt niet?', 'Laadpaal foutcodes per merk'], 'per merk'),
    'fz-cv':           ('foutcodezoeker', '/cv-ketels.html', ['Storingen van cv-ketels oplossen', 'Cv-ketel foutcode opzoeken', 'Cv-ketel doet het niet?'], 'per merk'),
    'fz-auto':         ('foutcodezoeker', '/auto.html', ['Waarschuwingslampjes en storingen van je auto', 'Auto storing zelf herkennen', 'Wat betekent dat lampje in je auto?'], 'eerst zelf checken'),
    'fz-koel':         ('foutcodezoeker', '/koelkasten.html', ['Storingen van koelkasten oplossen', 'Koelkast koelt niet meer?', 'Koelkast foutcodes per merk'], 'eerst zelf proberen, dan pas vervangen'),
    'fz-oven':         ('foutcodezoeker', '/ovens.html', ['Storingen van ovens oplossen', 'Oven geeft een foutcode?', 'Oven doet het niet meer?'], 'eerst zelf proberen, dan pas vervangen'),
    'fz-kook':         ('foutcodezoeker', '/kookplaten.html', ['Storingen van kookplaten oplossen', 'Inductieplaat geeft een foutcode?', 'Kookplaat foutcodes per merk'], 'eerst zelf proberen, dan pas vervangen'),
    'fz-stof':         ('foutcodezoeker', '/stofzuigers.html', ['Storingen van stofzuigers oplossen', 'Stofzuiger zuigt niet meer?', 'Stofzuiger repareren'], 'eerst zelf proberen, dan pas vervangen'),
    'fz-koffie':       ('foutcodezoeker', '/koffiemachines.html', ['Storingen van koffiemachines oplossen', 'Koffiemachine ontkalken en storingen', 'Koffiemachine doet het niet?'], 'eerst zelf proberen, dan pas vervangen'),
    'fz-laptop':       ('foutcodezoeker', '/laptops.html', ['Problemen met je laptop oplossen', 'Laptop start niet op?', 'Laptop repareren in plaats van vervangen'], 'eerst zelf proberen'),
    'fz-phone':        ('foutcodezoeker', '/smartphones.html', ['Problemen met je smartphone oplossen', 'Telefoon laadt niet of loopt vast?', 'Smartphone repareren'], 'eerst zelf proberen'),
    'fz-printer':      ('foutcodezoeker', '/printers.html', ['Printerstoringen oplossen', 'Printer geeft een foutmelding?', 'Printer doet het niet?'], 'per merk'),
    'fz-droger':       ('foutcodezoeker', '/drogers.html', ['Storingen van wasdrogers oplossen', 'Droger droogt niet meer?', 'Droger foutcodes per merk'], 'per merk'),
    'fz-vaat':         ('foutcodezoeker', '/vaatwassers.html', ['Storingen van vaatwassers oplossen', 'Vaatwasser geeft een foutcode?', 'Vaatwasser pompt niet af?'], 'per merk'),
    'fz-ebike':        ('foutcodezoeker', '/e-bikes.html', ['Storingen van e-bikes oplossen', 'E-bike foutcode opzoeken', 'E-bike doet het niet?'], 'per merk'),
}

# Nieuw apparaat nodig? De exacte categorie in de prijsvergelijker op Bespaarvriend
for _k, _pad, _naam in [('was', 'witgoed/wasmachines', 'wasmachines'), ('droger', 'witgoed/wasdrogers', 'wasdrogers'),
                        ('vaat', 'witgoed/vaatwassers', 'vaatwassers'), ('koel', 'witgoed/koelkasten', 'koelkasten'),
                        ('oven', 'keuken/ovens', 'ovens'), ('kook', 'keuken/kookplaten', 'kookplaten'),
                        ('stof', 'huishouden/stofzuigers', 'stofzuigers'), ('laptop', 'computers-en-laptops/laptops', 'laptops'),
                        ('printer', 'computers-en-laptops/printers', 'printers'), ('phone', 'telefonie-en-tablets/smartphones', 'smartphones'),
                        ('tv', 'tv-en-audio/televisies', 'televisies')]:
    D['bv-el-' + _k] = ('elektrovergelijk', f'/{_pad}/', [f'Prijzen van {_naam} vergelijken', f'Nieuwe {_naam} vergelijken', f'Toch een nieuwe kopen? Vergelijk {_naam}'],
                        'bij Nederlandse webshops, ook met verzendkosten')

# Landen voor EuroRoadRules (ook voor bestemmingen bij Vluchtwijzer/Vakantiewijzer)
LANDEN = {
    'duitsland': ('Duitsland', ['duitsland', 'duitse', 'weeze', 'dusseldorf', 'düsseldorf', 'keulen', 'aken', 'gronau', 'kleve', 'emmerich', 'goch', 'nordhorn', 'bocholt', 'vreden', 'elten', 'kranenburg', 'straelen', 'herzogenrath', 'kaldenkirchen', 'selfkant', 'bentheim', 'emlichheim']),
    'belgie': ('België', ['belgie', 'belgië', 'belgische', 'zaventem', 'brussel', 'charleroi', 'lanaken', 'maaseik', 'zelzate', 'baarle', 'poppel', 'lommel', 'hamont', 'vise', 'visé', 'hoogstraten']),
    'frankrijk': ('Frankrijk', ['frankrijk', 'franse', 'parijs']),
    'spanje': ('Spanje', ['spanje', 'alicante', 'malaga', 'barcelona', 'costa']),
    'portugal': ('Portugal', ['portugal', 'faro', 'lissabon', 'algarve']),
    'italie': ('Italië', ['italie', 'italië', 'rome', 'gardameer', 'toscane']),
    'oostenrijk': ('Oostenrijk', ['oostenrijk', 'wintersport', 'skivakantie']),
    'zwitserland': ('Zwitserland', ['zwitserland']),
    'turkije': ('Turkije', ['turkije', 'antalya', 'istanbul']),
    'griekenland': ('Griekenland', ['griekenland', 'kreta']),
}

# Onderwerpregels: (woorden, doelen in volgorde van belang)
REGELS = [
    (['energiebelasting', 'belastingvermindering'], ['bv-eb', 'sw-home']),
    (['netbeheer', 'transportkosten', 'nettarief', 'nettarieven'], ['bv-netbeheer']),
    (['vastrecht', 'vaste leveringskosten'], ['bv-vastrecht']),
    (['vast contract', 'variabel contract', 'vast energiecontract', 'variabel energiecontract'], ['bv-contracttype', 'sw-dynamisch']),
    (['noodfonds', 'energiearmoede', 'energietoeslag'], ['bv-noodfonds']),
    (['isoleren', 'isolatie', 'spouwmuur', 'dakisolatie', 'vloerisolatie', 'tochtstrip'], ['bv-isoleren', 'bv-isde']),
    (['houtkachel', 'pelletkachel', 'stookwijzer', 'openhaard', 'open haard'], ['bv-kachel']),
    (['zonnepanelen kopen', 'zonnepanelen lonen', 'terugverdientijd'], ['bv-zon', 'sc-home']),
    (['waterschade', 'lekkage', 'inboedel', 'opstal'], ['bv-woonverz']),
    (['kerst', 'feestdagen', 'sinterklaas', 'oudejaarsavond', 'gourmet'], ['bv-feest', 'gb-home']),
    (['toeslagen', 'zorgtoeslag', 'huurtoeslag', 'kindgebonden budget', 'bijstand', 'laag inkomen', 'minimaregeling'], ['bv-regelingen']),
    (['student', 'studiefinanciering'], ['bv-student']),
    (['aow', 'gepensioneerd', 'pensioen', 'senioren'], ['bv-aow']),
    (['huishoudboekje', 'uitgaven bijhouden', 'maandbudget', 'huishoudgeld'], ['bv-huishouden', 'bv-vastelasten']),
    (['abonnementen', 'abonnement opzeggen'], ['bv-abonnement']),
    (['internetabonnement', 'glasvezel', 'internetaanbieder', 'internet en tv'], ['bv-internetalg']),
    (['dynamisch', 'stroomprijs', 'kwartierprijs', 'uurprijs', 'epex'], ['sw-vandaag', 'sw-dynamisch', 'bv-energie']),
    (['salder', 'teruglever', 'zonnepane', 'zonnestroom', 'omvormer', 'solarbank', 'zonneplan'], ['sc-home', 'sw-negatief', 'bv-salderen', 'fz-zon']),
    (['thuisbatterij', 'thuisaccu'], ['sc-batterij', 'sw-batterij']),
    (['energiecontract', 'energieleverancier', 'energierekening', 'energieprijs', 'stroom en gas', 'energie'], ['bv-energie', 'sw-home', 'bv-rekening']),
    (['gasprijs', 'gasverbruik'], ['sw-gas', 'bv-rekening']),
    (['warmtepomp'], ['fz-wp', 'bv-wp', 'bv-isde', 'sw-home']),
    (['cv-ketel', 'cv ketel', 'verwarming'], ['fz-cv', 'bv-rekening']),
    (['laadpaal', 'laadpalen', 'elektrische auto'], ['fz-laad', 'sw-home']),
    (['wasmachine'], ['fz-was', 'sw-wasmachine', 'bv-el-was']),
    (['droger', 'wasdroger'], ['fz-droger', 'bv-el-droger']),
    (['vaatwasser'], ['fz-vaat', 'bv-el-vaat']),
    (['koelkast', 'vriezer', 'koel-vriescombinatie'], ['fz-koel', 'bv-el-koel']),
    (['oven', 'magnetron', 'combimagnetron'], ['fz-oven', 'bv-el-oven']),
    (['kookplaat', 'kookplaten', 'inductie'], ['fz-kook', 'bv-el-kook']),
    (['stofzuiger', 'robotstofzuiger'], ['fz-stof', 'bv-el-stof']),
    (['koffiemachine', 'espressomachine', 'koffiezetapparaat'], ['fz-koffie', 'bv-elektronica']),
    (['laptop', 'chromebook', 'notebook'], ['fz-laptop', 'bv-el-laptop']),
    (['printer', 'printers', 'labelprinter'], ['fz-printer', 'bv-el-printer']),
    (['televisie', 'tv'], ['bv-el-tv']),
    (['witgoed'], ['bv-elektronica']),
    (['smartphone', 'telefoon', 'mobiel abonnement', 'sim-only', 'sim only'], ['bv-refurb', 'fz-phone', 'bv-el-phone']),
    (['tanken', 'benzine', 'diesel', 'brandstof', 'lpg', 'accijns', 'tankstation'], ['tw-home', 'er-tol', 'tw-tips']),
    (['vignet', 'tol', 'milieuzone', 'milieusticker', 'umweltplakette', 'crit\'air', 'snelweg'], ['er-vignet', 'er-tol', 'tw-home']),
    (['met de auto', 'autovakantie', 'roadtrip', 'route'], ['er-vertrek', 'tw-tips', 'vk-home', 'bv-reisverz']),
    (['camper', 'caravan', 'camping', 'kamperen'], ['er-camper', 'vk-camping']),
    (['wegenbelasting', 'motorrijtuigenbelasting', 'autokosten'], ['bv-auto', 'tw-tips']),
    (['waarschuwingslampje', 'motorstoring', 'auto start niet', 'auto storing', 'autostoring'], ['fz-auto', 'bv-auto']),
    (['autoverzekering', 'no-claim'], ['bv-autovgl', 'bv-autoverz']),
    (['vlucht', 'vliegen', 'vliegticket', 'vliegveld', 'airport', 'luchthaven', 'vliegrechten'], ['vw-home', 'vw-vliegveld', 'bv-reisverz']),
    (['vakantie', 'pakketreis', 'all-inclusive', 'all inclusive', 'zonvakantie', 'stedentrip', 'hotel', 'vakantiepark'], ['vk-home', 'bv-reisverz', 'vw-home']),
    (['schoolvakantie', 'meivakantie', 'zomervakantie', 'herfstvakantie', 'kerstvakantie'], ['vk-school', 'vk-home']),
    (['reisverzekering', 'annuleringsverzekering', 'europese zorgpas', 'zorgpas'], ['bv-reisverz', 'vk-home']),
    (['boodschappen', 'supermarkt', 'aanbieding', 'huismerk', 'albert heijn', 'jumbo', 'lidl', 'aldi'], ['gb-home', 'gb-goedkoopst', 'bv-boodschappen']),
    (['vaste lasten', 'budget', 'rondkomen', 'geldzaken', 'noodbuffer'], ['bv-vastelasten']),
    (['e-bike', 'ebike', 'elektrische fiets'], ['fz-ebike']),
    (['storing', 'foutcode', 'kapot', 'reparatie', 'repareren'], ['fz-home']),
]

# Vaste buren als een pagina geen duidelijk onderwerp heeft (alleen op de startpagina en uitlegpagina's)
BUREN = {
    'bespaarvriend': ['gb-home', 'sw-home'],
    'boodschappen': ['bv-vastelasten', 'bv-boodschappen'],
    'stroomwekker': ['sc-home', 'bv-energie'],
    'salderingscheck': ['sw-batterij', 'bv-salderen'],
    'tankwijzer': ['er-tol', 'bv-auto'],
    'euroroadrules': ['tw-home', 'vk-home'],
    'vluchtwijzer': ['vk-home', 'bv-reisverz'],
    'vakantiewijzer': ['vw-home', 'er-vertrek'],
    'foutcodezoeker': ['bv-elektronica', 'bv-vastelasten'],
    'elektrovergelijk': ['bv-vastelasten', 'fz-home'],
    'p2000': ['bv-vastelasten', 'gb-home'],
}

# Op duizenden bijna gelijke detailpagina's (producten, tankstations, plaatsen) geen blok: steeds dezelfde link
# op duizenden pagina's lijkt een sitewide link. Daar wel de gedeelde identiteit en de footerlink.
GEEN_BLOK = re.compile(r'^/(product|vergelijk|merkproducten|tankstation|aanbieding|maaltijden|elektronica/product|goedkoopste-supermarkt-in/[^/]+)/', re.I)
# Doelsites die per bronsite niet passen
NIET_NAAR = {'foutcodezoeker': {'tankwijzer', 'euroroadrules', 'vluchtwijzer', 'vakantiewijzer'}}

OVERSLAAN = re.compile(r'(^|/)(404|google[0-9a-f]+|bedankt|admin|embed|widget|privacy|gebruiksvoorwaarden|disclaimer|contact|cookies?)(/|\.html|$)', re.I)
CSS = ('.nw{box-sizing:border-box;max-width:760px;margin:28px auto;padding:16px 18px;border:1px solid #DCE2EA;border-radius:12px;'
       'background:#fff;color:#14213A;line-height:1.45;text-align:left}'
       '.nw .nw-k{margin:0 0 8px;font-weight:700;font-size:1rem;color:#0F2340}'
       '.nw ul{margin:0;padding:0;list-style:none}.nw li{margin:0;padding:7px 0;border-top:1px solid #EEF2F7}'
       '.nw li:first-child{border-top:0}.nw a{color:#0F2340;font-weight:600;text-decoration:underline;text-underline-offset:2px}'
       '.nw .nw-u{display:block;color:#5B6677;font-size:.9rem}.nw .nw-s{font-weight:600}'
       '.bv-pad{margin:0;padding:7px 14px;background:#0F2340;color:#fff;font-size:13px;line-height:1.4;text-align:center}.bv-pad a{color:#fff;text-decoration:underline;text-underline-offset:2px}'
       '.nw-voet{margin:10px auto 0;font-size:13px;opacity:.85;text-align:center}.nw-voet a{color:inherit;text-decoration:underline}')


def _schoon(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)).strip().lower()


def _heeft(woord, tekst):
    return re.search(r'(?<![a-z\u00e0-\u00ff])' + re.escape(woord), tekst) is not None


def _kies(variant_key, opties):
    h = int(hashlib.md5(variant_key.encode()).hexdigest(), 16)
    return opties[h % len(opties)]


def doel_url(key):
    site, pad, _, _ = D[key]
    return SITES[site]['url'] + pad


def land_doel(land, eigen):
    if eigen == 'euroroadrules':
        return None
    naam, _ = LANDEN[land]
    return ('euroroadrules', f'/nl/{land}/', [f'Met de auto naar {naam}: tol, milieuzones en regels', f'Verkeersregels en tol in {naam}', f'Autorijden in {naam}: wat moet je weten?'], 'actueel per land')


def kies_links(site, rel, html):
    tm = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    hm = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S | re.I)
    dm = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', html, re.I)
    titel = _schoon(tm.group(1)) if tm else ''
    kop = _schoon(hm.group(1)) if hm else ''
    pad = rel.lower().replace('-', ' ').replace('/', ' ')
    beschr = (dm.group(1) if dm else '').lower() + ' ' + pad
    sterk = f' {titel} {kop} '
    scores = {}
    for woorden, doelen in REGELS:
        s = 0
        for w in woorden:
            if _heeft(w, sterk):
                s += 3
            elif _heeft(w, beschr):
                s += 1
        if s >= 2:  # minimaal één treffer in titel/kop, of meerdere in adres/omschrijving
            for i, k in enumerate(doelen):
                scores[k] = max(scores.get(k, 0), s * 10 - i)
    kandidaten = sorted(scores, key=lambda k: -scores[k])
    gekozen, sites_gehad = [], set()
    # 1. Land-specifiek (bijv. vliegen naar Faro -> autorijden in Portugal; tanken in Kleve -> Duitsland)
    for land, (_, woorden) in LANDEN.items():
        if any(_heeft(w, sterk) for w in woorden):
            ld = land_doel(land, site)
            if ld:
                gekozen.append(ld); sites_gehad.add('euroroadrules')
            if site != 'tankwijzer' and land in ('duitsland', 'belgie') and any(x in sterk for x in ('vlieg', 'airport', 'auto', 'rijden', 'grens', 'duitsland', 'belgi')):
                gekozen.append(D['tw-de' if land == 'duitsland' else 'tw-be']); sites_gehad.add('tankwijzer')
            break
    # 2. Onderwerpregels
    for k in kandidaten:
        if len(gekozen) >= 3:
            break
        d = D[k]
        if d[0] == site or d[0] in sites_gehad or d[0] in NIET_NAAR.get(site, ()):
            continue
        gekozen.append(d); sites_gehad.add(d[0])
    # 3. Buren: alleen op de startpagina of als er niets inhoudelijks gevonden is op een uitlegpagina
    if not gekozen and (rel in ('/', '/index.html') or re.search(r'(gids|kennisbank|over|nl/index)', rel)):
        for k in BUREN.get(site, []):
            d = D[k]
            if d[0] not in sites_gehad:
                gekozen.append(d); sites_gehad.add(d[0])
    return gekozen[:3]


def blok(site, rel, links):
    items = []
    for s, pad, ankers, uitleg in links:
        anker = _kies(rel + pad, ankers)
        items.append(f'<li><a href="{SITES[s]["url"]}{pad}">{anker}</a>'
                     f'<span class="nw-u"><span class="nw-s">{SITES[s]["naam"]}</span> &middot; {uitleg}</span></li>')
    return ('<aside class="nw" aria-label="Ook handig bij dit onderwerp"><p class="nw-k">Ook handig bij dit onderwerp</p>'
            f'<ul>{"".join(items)}</ul></aside>')


def ld_netwerk(site):
    s = SITES[site]
    erik = {"@type": "Person", "@id": ERIK_ID, "name": "Erik Beltman", "url": BV + "/over/",
            "homeLocation": {"@type": "Place", "name": "Rijssen"},
            "sameAs": [v['url'] + (v['over'] or '/') for k, v in SITES.items() if k != 'bespaarvriend']}
    org = {"@type": "Organization", "@id": ORG_ID, "name": "Bespaarvriend", "url": BV + "/",
           "founder": {"@id": ERIK_ID}, "logo": BV + "/apple-touch-icon.png",
           "sameAs": ["https://www.facebook.com/bespaarvriend.nl", "https://www.instagram.com/bespaarvriend/",
                      "https://www.tiktok.com/@bespaarvriendje", "https://www.youtube.com/@Bespaarvriend"]}
    graph = [erik, org]
    if site != 'bespaarvriend':
        graph.append({"@type": "WebSite", "@id": s['url'] + "/#netwerk-site", "name": s['naam'], "url": s['url'] + "/",
                      "description": s['wat'], "inLanguage": "nl-NL", "creator": {"@id": ERIK_ID}, "publisher": {"@id": ORG_ID},
                      "isPartOf": {"@type": "WebSite", "@id": BV + "/netwerk/#netwerk", "name": "Bespaarvriend-netwerk", "url": HUB}})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(',', ':')) + '</script>'


VOET = (f'<p class="nw-voet">Gemaakt door Erik Beltman &middot; onderdeel van het <a href="{HUB}">Bespaarvriend-netwerk</a> '
        'van gratis bespaarsites</p>')


def stroomwekker_voet(s):
    # Stroomwekker had een vaste lijst van 11 sites in elke footer (ook privé-apps). Dat ziet Google als linkruil.
    # Vervangen door de sites die echt bij energie horen plus de netwerkpagina.
    nieuw = ('<nav class="twee" aria-label="Ook van de maker">'
             f'<a href="{SITES["salderingscheck"]["url"]}/">Salderingscheck</a>'
             f'<a href="{BV}/energiecontract-vergelijken/">Energiecontracten vergelijken</a>'
             f'<a href="{SITES["foutcodezoeker"]["url"]}/warmtepompen.html">Storing warmtepomp</a>'
             f'<a href="{HUB}">Alle sites van de maker</a></nav>')
    return re.sub(r'<nav class="twee" aria-label="Ook van de maker">.*?</nav>', nieuw, s, count=1, flags=re.S)


def verwerk(map_, site):
    root = pathlib.Path(map_)
    (root / 'netwerk.css').write_text(CSS + '\n', encoding='utf-8')
    n = nb = 0
    for p in root.rglob('*.html'):
        if any(x in p.parts for x in ('node_modules', 'huisstijl', '.git')):
            continue
        rel = '/' + p.relative_to(root).as_posix()
        if rel.endswith('/index.html'):
            rel = rel[:-10] or '/'
        s = p.read_text(encoding='utf-8', errors='ignore')
        s2 = verhuis_links(s)
        if s2 != s:
            p.write_text(s2, encoding='utf-8'); s = s2
        if 'nw-voet' in s or '<body' not in s or '</head>' not in s:
            continue
        if OVERSLAAN.search(rel):
            continue
        if re.search(r'<meta[^>]+name="robots"[^>]+noindex', s, re.I) or re.search(r'http-equiv="refresh"', s, re.I):
            continue
        if site == 'euroroadrules' and not re.search(r'<html[^>]*\blang="nl', s, re.I):
            continue  # alleen de Nederlandstalige pagina's linken naar Nederlandse sites
        if site == 'stroomwekker':
            s = stroomwekker_voet(s)
        s = s.replace('</head>', '<link rel="stylesheet" href="/netwerk.css">' + ld_netwerk(site) + '</head>', 1)
        # Niet op de startpagina van Bespaarvriend: die linkt als spil al naar alle onderdelen
        links = kies_links(site, rel, s) if '<h1' in s.lower() and not GEEN_BLOK.search(rel) and not (site == 'bespaarvriend' and rel == '/') else []
        if links:
            b = blok(site, rel, links)
            if '</main>' in s:
                i = s.rfind('</main>'); s = s[:i] + b + s[i:]
            elif re.search(r'<footer', s, re.I):
                m = list(re.finditer(r'<footer', s, re.I))[-1]; s = s[:m.start()] + b + s[m.start():]
            else:
                i = s.rfind('</body>'); s = s[:i] + b + s[i:]
            nb += 1
        if site == 'bespaarvriend':
            pass  # de spil zelf: footer linkt al naar alle hulpmiddelen, geen dubbele 'Gemaakt door'-regel
        elif '</footer>' in s:
            i = s.rfind('</footer>'); s = s[:i] + VOET + s[i:]
        else:
            i = s.rfind('</body>'); s = s[:i] + VOET + s[i:]
        p.write_text(s, encoding='utf-8'); n += 1
    for p in root.rglob('*'):
        if p.is_file() and p.suffix in ('.xml', '.txt', '.js', '.json', '.webmanifest') and p.stat().st_size < 20_000_000 and '.git' not in p.parts:
            t = p.read_text(encoding='utf-8', errors='ignore'); t2 = verhuis_links(t)
            if t2 != t:
                p.write_text(t2, encoding='utf-8')
    print(f'netwerk {site}: {n} pagina\'s gekoppeld, {nb} met inhoudelijke links')


def hub_html():
    """Inhoud van de netwerkpagina op Bespaarvriend (body + JSON-LD), gebruikt door bespaarvriend/build.py."""
    groepen = [
        ('Energie en zonnepanelen', ['stroomwekker', 'salderingscheck']),
        ('Boodschappen', ['boodschappen']),
        ('Auto en onderweg', ['tankwijzer', 'euroroadrules']),
        ('Vakantie en vliegen', ['vluchtwijzer', 'vakantiewijzer']),
        ('Geldzaken en administratie', ['bonnenboek', 'alles-op-orde']),
        ('Elektronica en witgoed', ['elektrovergelijk']),
        ('Repareren in plaats van vervangen', ['foutcodezoeker']),
        ('Handig in je buurt', ['p2000']),
    ]
    delen = []
    for kop, ks in groepen:
        kaarten = ''.join(f'<li><a href="{SITES[k]["url"]}/"><b>{SITES[k]["naam"]}</b></a><br>{SITES[k]["wat"]}'
                          + (f' <a href="{SITES[k]["url"]}{SITES[k]["over"]}">Over {SITES[k]["naam"]}</a>' if SITES[k]["over"] else '') + '</li>' for k in ks)
        delen.append(f'<h2>{kop}</h2><ul class="netwerk-lijst">{kaarten}</ul>')
    body = ''.join(delen)
    lijst = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": HUB + "#pagina", "name": "Het Bespaarvriend-netwerk",
             "url": HUB, "inLanguage": "nl-NL", "publisher": {"@id": ORG_ID}, "author": {"@id": ERIK_ID},
             "mainEntity": {"@type": "ItemList", "@id": HUB + "#netwerk", "name": "Gratis bespaarsites van Erik Beltman",
                            "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                                 "item": {"@type": "WebSite", "name": SITES[k]['naam'], "url": SITES[k]['url'] + '/',
                                                          "description": SITES[k]['wat'], "creator": {"@id": ERIK_ID}, "publisher": {"@id": ORG_ID}}}
                                                for i, k in enumerate([k for _, ks in groepen for k in ks])]}}
    return body, lijst


if __name__ == '__main__':
    verwerk(sys.argv[1], sys.argv[2])
