import fs from 'node:fs';
const UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36';
const out={};
async function f(url,opts={}){try{const r=await fetch(url,{...opts,headers:{'User-Agent':UA,'Accept-Language':'nl-NL',...(opts.headers||{})},signal:AbortSignal.timeout(30000)});const t=await r.text();return {st:r.status,t};}catch(e){return {st:0,t:String(e)}}}
const js=(await f('https://www.dirk.nl/_nuxt/ksPmT412.js')).t;
let i=js.indexOf('Fd={Query:'); if(i<0) i=js.indexOf('{Query:{autoComplete');
out.typemap=js.slice(i,i+6000);
out.offerHits=(js.match(/.{0,250}[Oo]ffer.{0,250}/g)||[]).filter(s=>/query|Query|gql|offers\(/.test(s)).slice(0,25);
out.runtime=(js.match(/.{0,100}gatewayApiKey.{0,300}/g)||[]).slice(0,5);
const html=(await f('https://www.dirk.nl/aanbiedingen')).t;
out.cfg=(html.match(/.{0,200}gatewayApiKey.{0,300}/g)||[]).slice(0,3);
out.nuxtData=(html.match(/<script[^>]*id="__NUXT_DATA__"[^>]*>([\s\S]{0,3000})/)||[])[1];
out.htmlOffer=(html.match(/.{0,150}(offerId|OfferId|offerPrice).{0,250}/g)||[]).slice(0,8);
// other dirk chunks
const chunks=[...new Set(js.match(/[A-Za-z0-9_-]{6,12}\.js/g)||[])];
out.nchunks=chunks.length; out.chunkHits=[];
for(const c of chunks.slice(0,250)){const t=(await f('https://www.dirk.nl/_nuxt/'+c)).t;const m=t.match(/.{0,300}(offers?\s*\(|Offers\(|listOffers|webOffers|offerGroups|departments?\s*:).{0,400}/g);if(m&&m.length)out.chunkHits.push({c,m:m.slice(0,4)});if(out.chunkHits.length>12)break;}
// Hoogvliet alternatives
for(const u of ['https://www.hoogvliet.com/graphql','https://www.hoogvliet.com/api/promotions','https://www.hoogvliet.com/aanbiedingen?_rsc=1','https://hoogvliet.com/aanbiedingen','https://www.hoogvliet.com/sitemap.xml','https://www.hoogvliet.com/robots.txt']){const r=await f(u);out['hv '+u]={st:r.st,t:r.t.slice(0,400)};}
fs.writeFileSync('probe/uit.json',JSON.stringify(out,null,1));
