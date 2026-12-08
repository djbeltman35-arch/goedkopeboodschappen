import fs from 'node:fs';
const UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36';
const out={};
const r=await fetch('https://www.dirk.nl/aanbiedingen',{headers:{'User-Agent':UA,'Accept-Language':'nl-NL'}});
const html=await r.text(); out.st=r.status;
const m=html.match(/<script[^>]*id="__NUXT_DATA__"[^>]*>([\s\S]*?)<\/script>/);
out.heeft=!!m;
if(m){
  const a=JSON.parse(m[1]); out.len=a.length;
  const memo=new Map();
  const rev=(i,d=0)=>{ if(typeof i!=='number'||d>12) return i; if(memo.has(i)) return memo.get(i); const v=a[i];
    if(Array.isArray(v)){ if(typeof v[0]==='string'&&['Reactive','ShallowReactive','Ref','ShallowRef','EmptyRef','Set','Map','Date'].includes(v[0])) return rev(v[1],d+1); const o=v.map(x=>rev(x,d+1)); memo.set(i,o); return o;}
    if(v&&typeof v==='object'){const o={}; for(const k in v)o[k]=rev(v[k],d+1); memo.set(i,o); return o;}
    return v;};
  const offers=[];
  a.forEach((v,i)=>{ if(v&&typeof v==='object'&&!Array.isArray(v)&&'offerId' in v&&'actionPrice' in v) offers.push(rev(i)); });
  out.n=offers.length; out.voorbeeld=offers.slice(0,3); out.sleutels=offers[0]&&Object.keys(offers[0]);
}
fs.writeFileSync('probe/uit.json',JSON.stringify(out,null,1));
