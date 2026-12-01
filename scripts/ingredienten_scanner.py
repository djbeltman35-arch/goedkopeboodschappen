"""Ingrediëntenscanner: scan de streepjescode van eten of een verzorgingsproduct en zie ingrediënten, allergenen,
E-nummers en Nutri-Score. Gegevens van Open Food Facts en Open Beauty Facts (open databases, ODbL).
Alles gebeurt in de browser: er wordt niets bewaard of naar deze site gestuurd."""

CSS = """
.iscan{background:#fff;border:1px solid var(--line,#dde3ea);border-radius:14px;padding:16px;margin:14px 0}
.iscan .knoppen{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 10px}
.iscan label.btn-line{display:inline-flex;align-items:center;gap:6px;padding:10px 16px;border:2px solid var(--line,#dde3ea);border-radius:12px;background:#fff;font-weight:700;cursor:pointer;min-height:44px}
.iscan .knoppen{align-items:center}
.iscan video{width:100%;max-height:300px;border-radius:10px;background:#000;object-fit:cover}
.iscan form{display:flex;gap:8px;margin-top:10px}.iscan input{flex:1;min-width:0;font:inherit;padding:10px;border:1px solid #c9d2dc;border-radius:10px}
.iscan .msg{margin:8px 0 0;color:var(--muted,#555)}
.iresult{margin-top:14px}.iresult .kop{display:flex;gap:12px;align-items:flex-start}.iresult .kop img{width:84px;height:84px;object-fit:contain;border-radius:8px;background:#f4f6f8}
.iresult h2{margin:0 0 4px;font-size:1.25rem}.iresult .merk{color:var(--muted,#555);margin:0}
.ilabels{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}.ilabels span{padding:4px 10px;border-radius:99px;font-size:.9rem;background:#eef2f7}
.ilabels .goed{background:#dff3e6}.ilabels .matig{background:#fff3cd}.ilabels .slecht{background:#fde2e1}
.iblok{border-top:1px solid #eef2f7;padding:10px 0}.iblok h3{margin:0 0 6px;font-size:1.05rem}.iblok ul{margin:0;padding-left:20px}
.ilet{color:#9b2c2c}.ilet b{color:#9b2c2c}
"""

# Veelvoorkomende E-nummers met een begrijpelijke naam. "let" = om bekend te weten (niet verboden, wel goed om te weten).
E = {
 "e100": ("Curcumine (geel)", ""), "e101": ("Riboflavine (vitamine B2)", ""), "e120": ("Karmijn (rood, van luizen)", "Niet vegetarisch."),
 "e129": ("Allurarood", "Kan volgens de EU de activiteit en aandacht van kinderen beïnvloeden."), "e102": ("Tartrazine (geel)", "Kan volgens de EU de activiteit en aandacht van kinderen beïnvloeden."),
 "e110": ("Zonnegeel", "Kan volgens de EU de activiteit en aandacht van kinderen beïnvloeden."), "e122": ("Azorubine (rood)", "Kan volgens de EU de activiteit en aandacht van kinderen beïnvloeden."),
 "e124": ("Ponceau 4R (rood)", "Kan volgens de EU de activiteit en aandacht van kinderen beïnvloeden."), "e104": ("Chinolinegeel", "Kan volgens de EU de activiteit en aandacht van kinderen beïnvloeden."),
 "e150a": ("Karamel (kleur)", ""), "e150c": ("Ammoniakkaramel (kleur)", ""), "e150d": ("Sulfietammoniakkaramel (kleur)", ""), "e160a": ("Caroteen (oranje)", ""),
 "e160c": ("Paprika-extract (kleur)", ""), "e162": ("Bietenrood", ""), "e170": ("Calciumcarbonaat", ""),
 "e200": ("Sorbinezuur (conservering)", ""), "e202": ("Kaliumsorbaat (conservering)", ""), "e211": ("Natriumbenzoaat (conservering)", ""),
 "e220": ("Zwaveldioxide (sulfiet)", "Sulfiet: let op bij astma of sulfietgevoeligheid."), "e223": ("Natriummetabisulfiet (sulfiet)", "Sulfiet: let op bij astma of sulfietgevoeligheid."),
 "e224": ("Kaliummetabisulfiet (sulfiet)", "Sulfiet: let op bij astma of sulfietgevoeligheid."), "e250": ("Natriumnitriet (vleeswaren)", "Nitriet: beter met mate eten."),
 "e251": ("Natriumnitraat", "Nitraat: beter met mate eten."), "e252": ("Kaliumnitraat", "Nitraat: beter met mate eten."),
 "e260": ("Azijnzuur", ""), "e262": ("Natriumacetaat", ""), "e270": ("Melkzuur", ""), "e290": ("Koolzuur", ""), "e296": ("Appelzuur", ""),
 "e300": ("Ascorbinezuur (vitamine C)", ""), "e301": ("Natriumascorbaat", ""), "e306": ("Tocoferolen (vitamine E)", ""), "e322": ("Lecithine", ""), "e322i": ("Lecithine", ""),
 "e325": ("Natriumlactaat", ""), "e330": ("Citroenzuur", ""), "e331": ("Natriumcitraat", ""), "e332": ("Kaliumcitraat", ""), "e333": ("Calciumcitraat", ""),
 "e338": ("Fosforzuur", "Veel in cola."), "e339": ("Natriumfosfaat", ""), "e340": ("Kaliumfosfaat", ""), "e341": ("Calciumfosfaat", ""), "e392": ("Rozemarijnextract", ""),
 "e401": ("Natriumalginaat", ""), "e406": ("Agar", ""), "e407": ("Carrageen (verdikker)", ""), "e410": ("Johannesbroodpitmeel", ""), "e412": ("Guarpitmeel", ""),
 "e414": ("Arabische gom", ""), "e415": ("Xanthaangom", ""), "e420": ("Sorbitol (zoetstof)", "Veel ervan kan laxerend werken."), "e422": ("Glycerol", ""),
 "e440": ("Pectine", ""), "e450": ("Difosfaten", ""), "e451": ("Trifosfaten", ""), "e452": ("Polyfosfaten", ""), "e460": ("Cellulose", ""), "e466": ("Carboxymethylcellulose", ""),
 "e471": ("Mono- en diglyceriden van vetzuren", ""), "e472e": ("Emulgator (DATEM)", ""), "e476": ("Polyglycerolpolyricinoleaat", ""), "e481": ("Natriumstearoyllactylaat", ""),
 "e500": ("Natriumcarbonaten (bakpoeder)", ""), "e501": ("Kaliumcarbonaten", ""), "e503": ("Ammoniumcarbonaten", ""), "e504": ("Magnesiumcarbonaat", ""), "e508": ("Kaliumchloride", ""),
 "e551": ("Siliciumdioxide (antiklont)", ""), "e621": ("Mononatriumglutamaat (smaakversterker)", "Smaakversterker; sommige mensen zijn er gevoelig voor."),
 "e627": ("Dinatriumguanylaat (smaakversterker)", ""), "e631": ("Dinatriuminosinaat (smaakversterker)", ""), "e635": ("Ribonucleotiden (smaakversterker)", ""),
 "e900": ("Dimethylpolysiloxaan (antischuim)", ""), "e903": ("Carnaubawas", ""), "e904": ("Schellak", "Niet vegan."), "e920": ("L-cysteïne", ""),
 "e950": ("Acesulfaam-K (zoetstof)", ""), "e951": ("Aspartaam (zoetstof)", "Bevat een bron van fenylalanine: let op bij PKU."), "e952": ("Cyclamaat (zoetstof)", ""),
 "e954": ("Sacharine (zoetstof)", ""), "e955": ("Sucralose (zoetstof)", ""), "e960": ("Steviolglycosiden (stevia)", ""), "e965": ("Maltitol (zoetstof)", "Veel ervan kan laxerend werken."),
}

ALLERGEEN = {"gluten": "gluten", "milk": "melk", "eggs": "ei", "nuts": "noten", "peanuts": "pinda's", "soybeans": "soja", "fish": "vis",
             "crustaceans": "schaaldieren", "molluscs": "weekdieren", "celery": "selderij", "mustard": "mosterd", "sesame-seeds": "sesam",
             "sulphur-dioxide-and-sulphites": "sulfiet", "lupin": "lupine"}

# Ingrediënten in verzorgingsproducten die goed zijn om te weten (geen oordeel: veel mensen hebben er geen last van).
VERZORGING = [("methylisothiazolinone", "Methylisothiazolinone: een bekende oorzaak van contactallergie."),
              ("methylchloroisothiazolinone", "Methylchloroisothiazolinone: een bekende oorzaak van contactallergie."),
              ("paraben", "Parabenen: conserveermiddel. Toegestaan, maar sommige mensen kiezen liever zonder."),
              ("sodium lauryl sulfate", "Sodium lauryl sulfate: sterk reinigend, kan een gevoelige huid uitdrogen."),
              ("parfum", "Parfum: een van de meest voorkomende oorzaken van huidirritatie bij een gevoelige huid."),
              ("fragrance", "Parfum (fragrance): een van de meest voorkomende oorzaken van huidirritatie bij een gevoelige huid."),
              ("formaldehyde", "Formaldehyde(-afgevers): kan allergische reacties geven."),
              ("triclosan", "Triclosan: antibacteriële stof, in de EU sterk beperkt."),
              ("alcohol denat", "Alcohol denat.: kan de huid uitdrogen."),
              ("limonene", "Limonene: geurstof die allergie kan geven."), ("linalool", "Linalool: geurstof die allergie kan geven.")]

FAQ = [("Hoe werkt de ingrediëntenscanner?", "Richt je camera op de streepjescode van een product, of typ het nummer onder de streepjes over. Je ziet meteen de ingrediënten, allergenen, E-nummers en (bij eten) de Nutri-Score. Dat werkt voor eten en drinken en voor verzorgingsproducten zoals shampoo, douchegel en crème."),
       ("Waar komen de gegevens vandaan?", "Uit Open Food Facts en Open Beauty Facts: open databases waarin mensen wereldwijd de etiketten van producten invoeren. Staat een product er niet in, of klopt iets niet? Kijk dan altijd op het etiket. Dat is leidend, zeker bij een allergie."),
       ("Wordt mijn camerabeeld bewaard?", "Nee. Het beeld blijft op je telefoon en wordt alleen gebruikt om de streepjescode te lezen. Alleen het nummer van de streepjescode gaat naar Open Food Facts of Open Beauty Facts om het product op te zoeken."),
       ("Wat betekenen de E-nummers?", "E-nummers zijn hulpstoffen die in de EU zijn toegestaan, zoals citroenzuur (E330) of lecithine (E322). De meeste zijn onschuldig. Bij een paar zetten we erbij waar je op kunt letten, bijvoorbeeld sulfiet bij astma of aspartaam bij PKU."),
       ("Kan ik ook de prijs vergelijken?", "Ja. Onder het product staat een knop om het op te zoeken in onze vergelijking. Dan zie je bij welke supermarkt het nu het goedkoopst is."),
       ("Kost het iets?", "Nee. De scanner is gratis, zonder account en zonder reclame.")]

HEAD = '''<h1>Ingrediëntenscanner</h1><p class="lead">Scan de streepjescode van eten, drinken of een verzorgingsproduct. Je ziet direct wat erin zit: ingrediënten, allergenen, E-nummers en de Nutri-Score.</p>
<div class="iscan" id="iscan">
 <div class="knoppen"><button type="button" class="btn" id="istart">📷 Scan streepjescode</button><label class="btn-line">🖼️ Foto kiezen<input type="file" id="ifoto" accept="image/*" hidden></label></div>
 <video id="ivid" playsinline muted hidden></video>
 <form id="iform"><label class="sr" for="icode">Nummer onder de streepjescode</label><input id="icode" inputmode="numeric" pattern="[0-9]*" placeholder="Of typ het nummer, bijv. 8710400000000"><button class="btn" type="submit">Zoek</button></form>
 <p class="msg" id="imsg" aria-live="polite">Het camerabeeld blijft op je telefoon. Alleen het nummer wordt opgezocht.</p>
 <div class="iresult" id="ires" aria-live="polite"></div>
</div>'''

BODY = '''<h2>Wat zie je na het scannen?</h2><ul><li><b>Ingrediënten</b> zoals ze op het etiket staan.</li><li><b>Allergenen</b> en sporen (bijvoorbeeld gluten, melk, noten).</li>
<li><b>E-nummers</b> met een gewone naam, en waar je op kunt letten.</li><li><b>Nutri-Score</b> en hoe bewerkt een product is (NOVA).</li>
<li>Bij <b>verzorgingsproducten</b>: stoffen die bij een gevoelige huid vaker irritatie of allergie geven, zoals parfum en methylisothiazolinone.</li>
<li>Een knop om de <b>prijs te vergelijken</b> bij alle supermarkten.</li></ul>
<p class="note">Gegevens van <a href="https://world.openfoodfacts.org/" rel="noopener">Open Food Facts</a> en <a href="https://world.openbeautyfacts.org/" rel="noopener">Open Beauty Facts</a> (ODbL). Het etiket op de verpakking is altijd leidend, zeker bij een allergie.</p>'''

JS = r'''<script>
(()=>{const E=__E__,AL=__AL__,VZ=__VZ__;
const $=i=>document.getElementById(i),msg=t=>$("imsg").textContent=t,esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
let stream=null,bezig=false,zx=null;
const FMT=["ean_13","ean_8","upc_a","upc_e"];
const det=("BarcodeDetector" in window)?new BarcodeDetector({formats:FMT}):null;
function laadZX(){return zx||(zx=new Promise((ok,nok)=>{const s=document.createElement("script");s.src="https://cdn.jsdelivr.net/npm/@zxing/library@0.21.3/umd/index.min.js";s.onload=()=>ok(window.ZXing);s.onerror=nok;document.head.appendChild(s)}))}
function stop(){if(stream){stream.getTracks().forEach(t=>t.stop());stream=null}$("ivid").hidden=true;$("istart").textContent="📷 Scan streepjescode"}
async function start(){
 if(stream){stop();return}
 if(!navigator.mediaDevices?.getUserMedia){msg("Je browser kan de camera niet gebruiken. Kies een foto of typ het nummer.");return}
 try{stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:"environment"}},audio:false})}catch(e){msg("Geen toegang tot de camera. Geef toestemming, kies een foto of typ het nummer.");return}
 const v=$("ivid");v.srcObject=stream;v.hidden=false;await v.play();$("istart").textContent="✖ Stop camera";msg("Houd de streepjescode in beeld…");
 if(window.goatcounter?.count)goatcounter.count({path:"ingredienten/camera",event:true});
 if(det){const loop=async()=>{if(!stream)return;try{const r=await det.detect(v);if(r.length){gevonden(r[0].rawValue);return}}catch(e){}setTimeout(loop,250)};loop()}
 else{try{const Z=await laadZX();const rd=new Z.BrowserMultiFormatReader();
   rd.decodeFromVideoElementContinuously(v,(r)=>{if(r&&stream){rd.reset();gevonden(r.getText())}})}
  catch(e){msg("Scannen lukt niet in deze browser. Kies een foto of typ het nummer.")}}
}
async function vanFoto(f){
 msg("Foto lezen…");
 try{if(det){const b=await createImageBitmap(f);const r=await det.detect(b);if(r.length)return gevonden(r[0].rawValue)}
  else{const Z=await laadZX();const url=URL.createObjectURL(f);try{const r=await new Z.BrowserMultiFormatReader().decodeFromImageUrl(url);return gevonden(r.getText())}finally{URL.revokeObjectURL(url)}}}catch(e){}
 msg("Geen streepjescode gevonden. Maak een scherpe foto van dichtbij, of typ het nummer.")}
function gevonden(c){stop();c=String(c).replace(/\D/g,"");$("icode").value=c;zoek(c)}
async function haal(base,c){const r=await fetch(base+"/api/v2/product/"+c+".json?fields=product_name,product_name_nl,generic_name_nl,brands,quantity,ingredients_text_nl,ingredients_text,allergens_tags,traces_tags,additives_tags,nutriscore_grade,nova_group,image_front_small_url,labels_tags,ingredients_analysis_tags");if(!r.ok)return null;const j=await r.json();return j.status===1?j.product:null}
async function zoek(c){
 if(bezig)return;if(!/^\d{8,14}$/.test(c)){msg("Een streepjescode heeft 8 tot 14 cijfers.");return}
 bezig=true;msg("Product opzoeken…");$("ires").innerHTML="";
 try{let p=await haal("https://world.openfoodfacts.org",c),soort="eten";
  if(!p){p=await haal("https://world.openbeautyfacts.org",c);soort="verzorging"}
  if(window.goatcounter?.count)goatcounter.count({path:"ingredienten/"+(p?soort:"onbekend"),event:true});
  if(!p){msg("");$("ires").innerHTML='<p>Dit product ('+esc(c)+') staat nog niet in de open database. Je kunt het zelf toevoegen via de app van <a href="https://world.openfoodfacts.org/" rel="noopener">Open Food Facts</a>; dan help je ook anderen.</p>';return}
  msg("");toon(p,soort,c)}
 catch(e){msg("Opzoeken lukte niet. Controleer je internet en probeer het nog eens.")}
 finally{bezig=false}}
function toon(p,soort,c){
 const naam=p.product_name_nl||p.product_name||p.generic_name_nl||"Onbekend product",ingr=p.ingredients_text_nl||p.ingredients_text||"";
 const tag=t=>String(t).replace(/^\w\w:/,"");
 const allerg=[...new Set((p.allergens_tags||[]).map(tag).map(t=>AL[t]||t.replace(/-/g," ")))];
 const sporen=[...new Set((p.traces_tags||[]).map(tag).map(t=>AL[t]||t.replace(/-/g," ")))].filter(t=>!allerg.includes(t));
 const add=(p.additives_tags||[]).map(tag);
 let h='<div class="kop">'+(p.image_front_small_url?'<img src="'+esc(p.image_front_small_url)+'" alt="" loading="lazy">':"")+'<div><h2>'+esc(naam)+'</h2><p class="merk">'+esc([p.brands,p.quantity].filter(Boolean).join(" · "))+'</p></div></div><div class="ilabels">';
 if(soort==="eten"){const ns=(p.nutriscore_grade||"").toUpperCase();if(/^[A-E]$/.test(ns))h+='<span class="'+("AB".includes(ns)?"goed":ns==="C"?"matig":"slecht")+'">Nutri-Score '+ns+'</span>';
  const nv={1:["Onbewerkt","goed"],2:["Keukeningrediënt","goed"],3:["Bewerkt","matig"],4:["Sterk bewerkt","slecht"]}[p.nova_group];if(nv)h+='<span class="'+nv[1]+'">'+nv[0]+' (NOVA '+p.nova_group+')</span>';
  const an=p.ingredients_analysis_tags||[];if(an.includes("en:vegan"))h+='<span class="goed">Vegan</span>';else if(an.includes("en:vegetarian"))h+='<span class="goed">Vegetarisch</span>';if(an.includes("en:palm-oil"))h+='<span class="matig">Bevat palmolie</span>'}
 else h+='<span>Verzorgingsproduct</span>';
 h+='</div>';
 if(allerg.length)h+='<div class="iblok"><h3>Allergenen</h3><p class="ilet"><b>'+esc(allerg.join(", "))+'</b></p>'+(sporen.length?'<p>Kan sporen bevatten van: '+esc(sporen.join(", "))+'</p>':"")+'</div>';
 else if(soort==="eten")h+='<div class="iblok"><h3>Allergenen</h3><p>Geen allergenen bekend in de database'+(sporen.length?'. Kan sporen bevatten van: '+esc(sporen.join(", ")):"")+'. Check bij een allergie altijd het etiket.</p></div>';
 h+='<div class="iblok"><h3>Ingrediënten</h3><p>'+(ingr?esc(ingr):"Nog geen ingrediëntenlijst in de database. Kijk op het etiket.")+'</p></div>';
 if(add.length)h+='<div class="iblok"><h3>E-nummers ('+add.length+')</h3><ul>'+add.map(a=>{const e=E[a];return '<li><b>'+esc(a.toUpperCase())+'</b> '+(e?esc(e[0])+(e[1]?' <span class="ilet">– '+esc(e[1])+'</span>':""):"")+'</li>'}).join("")+'</ul></div>';
 if(soort==="verzorging"&&ingr){const l=ingr.toLowerCase(),w=VZ.filter(([k])=>l.includes(k)).map(x=>x[1]);
  h+='<div class="iblok"><h3>Goed om te weten</h3>'+(w.length?'<ul>'+[...new Set(w)].map(t=>'<li class="ilet">'+esc(t)+'</li>').join("")+'</ul>':'<p>Geen van de bekende huidirriterende stoffen gevonden die wij nakijken.</p>')+'</div>'}
 const q=naam.split(/\s+/).slice(0,4).join(" ");
 h+='<p style="margin-top:12px"><a class="cta" href="/?q='+encodeURIComponent(q)+'">💶 Vergelijk de prijs</a></p><p class="note">Bron: '+(soort==="eten"?'<a href="https://world.openfoodfacts.org/product/'+esc(c)+'" rel="noopener">Open Food Facts</a>':'<a href="https://world.openbeautyfacts.org/product/'+esc(c)+'" rel="noopener">Open Beauty Facts</a>')+'. Het etiket is leidend.</p>';
 $("ires").innerHTML=h;$("ires").scrollIntoView({behavior:"smooth",block:"start"})}
$("istart").addEventListener("click",start);
$("ifoto").addEventListener("change",e=>{const f=e.target.files[0];if(f)vanFoto(f);e.target.value=""});
$("iform").addEventListener("submit",e=>{e.preventDefault();zoek($("icode").value.replace(/\D/g,""))});
const u=new URLSearchParams(location.search).get("code");if(u)zoek(u.replace(/\D/g,""));
})();
</script>'''

def js():
    import json
    return (JS.replace("__E__", json.dumps(E, ensure_ascii=False)).replace("__AL__", json.dumps(ALLERGEEN, ensure_ascii=False))
              .replace("__VZ__", json.dumps(VERZORGING, ensure_ascii=False)))
