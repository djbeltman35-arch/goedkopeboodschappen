import fs from 'node:fs';
const UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36';
const out={};
async function f(url,opts={}){try{const r=await fetch(url,{...opts,headers:{'User-Agent':UA,'Accept-Language':'nl-NL',...(opts.headers||{})},signal:AbortSignal.timeout(30000)});const t=await r.text();return {st:r.status,t,h:Object.fromEntries(r.headers)};}catch(e){return {st:0,t:String(e)}}}
const gq=(gw,q,h={})=>f(gw,{method:'POST',headers:{'Content-Type':'application/json',...h},body:JSON.stringify({query:q})});
const v='offerId headerText packaging offerPrice normalPrice startDate endDate';
// Dirk
let r=await gq('https://web-gateway.dirk.nl/graphql',`{listOffers(department:1,store:66){currentOffers{${v}}}}`);
out.dirk400={st:r.st,body:r.t.slice(0,2000),h:r.h};
r=await gq('https://web-deka-gateway.dekamarkt.nl/graphql',`{listOffers(department:1,store:283){currentOffers{${v}}}}`);
out.deka={st:r.st,body:r.t.slice(0,500)};
r=await gq('https://web-gateway.dirk.nl/graphql',`{__schema{queryType{fields{name args{name type{name kind ofType{name}}}}}}}`);
out.dirkSchema={st:r.st,body:r.t.slice(0,6000)};
r=await f('https://www.dirk.nl/aanbiedingen');
out.dirkHtmlSt=r.st; out.dirkHtmlLen=r.t.length;
const html=r.t;
out.dirkGateways=[...new Set(html.match(/https?:\/\/[a-z0-9.-]*(gateway|graphql|api)[a-z0-9./-]*/gi)||[])].slice(0,30);
out.dirkKeys=[...new Set(html.match(/(api[-_]?key|x-api-key|apikey)["':= ]+[^"',\s]{0,80}/gi)||[])].slice(0,10);
out.dirkScripts=[...new Set(html.match(/src="[^"]+\.js[^"]*"/g)||[])].slice(0,40);
out.dirkHtmlHead=html.slice(0,3000);
// find in scripts
const scripts=(html.match(/src="([^"]+\.js[^"]*)"/g)||[]).map(s=>s.slice(5,-1));
out.scriptHits=[];
for(const s of scripts.slice(0,40)){const u=s.startsWith('http')?s:'https://www.dirk.nl'+(s.startsWith('/')?'':'/')+s;const x=await f(u);const m=x.t.match(/.{0,200}(graphql|listOffers|api-key|apiKey|x-api-key).{0,300}/gi);if(m)out.scriptHits.push({u,m:m.slice(0,6)});}
// Hoogvliet
r=await f('https://www.hoogvliet.com/aanbiedingen');
out.hvSt=r.st; out.hvLen=r.t.length;
const m=r.t.match(/<script id="__NEXT_DATA__"[^>]*>([\s\S]*?)<\/script>/);
out.hvNext=!!m;
if(m){const j=JSON.parse(m[1]);const pp=j.props?.pageProps||{};out.hvKeys=Object.keys(pp);out.hvPP=JSON.stringify(pp).slice(0,4000);out.hvPeriods=(pp.promotionPeriods||[]).map(p=>({from:p.validFrom,to:p.validTo,wk:p.weekNr,g:(p.groups||[]).length}));}
else {out.hvHead=r.t.slice(0,3000); out.hvFlight=(r.t.match(/self\.__next_f/g)||[]).length; out.hvPromo=(r.t.match(/.{0,200}(promotionPeriod|validFrom|weekNr).{0,300}/g)||[]).slice(0,5);}
fs.writeFileSync('probe/uit.json',JSON.stringify(out,null,1));
