"""Het uitklapmenu rechtsboven (sinds 31 dec 2026, op alle pagina's). Ingedeeld op wat iemand wil doen, niet op hoe de site in elkaar zit.
Werkt zonder JavaScript (<details>). MENU_JS sluit het menu bij een tik ernaast, Escape of een gekozen link op dezelfde pagina."""
import datetime

DOEN = [("/#f", "🔎", "Prijs opzoeken", "Zoek een product en zie waar het het goedkoopst is"),
        ("/#lijst", "🛒", "Mijn boodschappenlijst", "Zie welke supermarkt het goedkoopst is voor jouw lijst"),
        ("/aanbiedingen/", "🔥", "Aanbiedingen", "Alle acties van deze week, per supermarkt"),
        ("/goedkoopste-supermarkt/", "🏆", "Goedkoopste supermarkt", "De ranglijst van vandaag"),
        ("/boodschappen-thuisbezorgd/", "🚚", "Thuis laten bezorgen", "Boodschappen, streekbox of maaltijdbox: wat past bij jou?")]
GROEPEN = [("Goedkoop eten", [("/weekbudget/", "Weekmenu binnen je budget"), ("/maaltijden/", "Goedkope maaltijden"), ("/eten-voor-50-euro-per-week/", "Eten voor € 50 per week"), ("/besparen/", "Bespaartips")]),
           ("Handige hulpjes", [("/kassabon-scannen/", "Kassabon scannen"), ("/voorraad-bijhouden/", "Voorraad bijhouden"), ("/ingredienten-scanner/", "Ingrediënten checken"), ("/goedkoopste-supermarkt-in/", "Goedkoopste in jouw stad")]),
           ("Online supermarkten", [("/online-boodschappen/", "Bezorgkosten vergelijken"), ("/supermarkt-van-de-week/", "Supermarkt van de week")]),
           ("Dieet en feest", [("/dieet/", "Glutenvrij, vegan, halal en meer"), ("/allergie/", "Allergie"), ("/feestdagen/", "Feestdagen")])]

def seizoen():
    d = datetime.date.today().isoformat()[5:]
    return ("/kerst/", "🎄 Kerstboodschappen") if "11-15" <= d <= "12-26" else ("/oud-en-nieuw/", "🎆 Oud en nieuw") if "12-27" <= d <= "12-31" else None

def menu(winkels):
    """winkels: [(id, naam)] met een aanbiedingenpagina."""
    s = seizoen()
    return ('<details class="hmenu"><summary><span class="hm-ic" aria-hidden="true"></span>Menu</summary><div class="hm-paneel"><p class="hm-kop">Wat wil je doen?</p><div class="hm-doen">'
        + "".join(f'<a href="{u}"><span class="hm-e" aria-hidden="true">{e}</span><span><b>{t}</b><small>{x}</small></span></a>' for u, e, t, x in DOEN) + '</div>'
        + (f'<a class="hm-nu" href="{s[0]}">{s[1]}</a>' if s else '')
        + '<div class="hm-winkels"><p class="hm-sub">Acties per supermarkt</p>' + "".join(f'<a href="/aanbiedingen/{i}/">{n}</a>' for i, n in winkels) + '</div><div class="hm-groepen">'
        + "".join(f'<div><p class="hm-sub">{k}</p>' + "".join(f'<a href="{u}">{t}</a>' for u, t in l) + '</div>' for k, l in GROEPEN)
        + '</div><p class="hm-voet"><a href="/nieuwsbrief/">Nieuwsbrief</a><a href="/contact/">Contact</a><a href="/over/">Over deze site</a></p></div></details>')

MENU_JS = ('<script>(function(){var m=document.querySelector("details.hmenu");if(!m)return;var p=m.querySelector(".hm-paneel");'
    'm.addEventListener("toggle",function(){document.documentElement.classList.toggle("hm-open",m.open)});'
    'document.addEventListener("click",function(e){if(!m.open)return;if(!m.contains(e.target)){m.open=false;return}var a=e.target.closest(".hm-paneel a");if(!a)return;m.open=false;'
    'if(location.pathname==="/"&&a.getAttribute("href")==="/#f"){var q=document.getElementById("q");if(q){e.preventDefault();q.scrollIntoView({block:"center"});q.focus()}}'
    'try{window.goatcounter&&goatcounter.count&&goatcounter.count({path:"menu"+a.getAttribute("href"),title:"Menu",event:true})}catch(x){}});'
    'document.addEventListener("keydown",function(e){if(e.key==="Escape"&&m.open){m.open=false;m.querySelector("summary").focus()}})})()</script>')
