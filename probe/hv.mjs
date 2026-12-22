import fs from 'node:fs';
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36';
const G = 'https://www.hoogvliet.com/graphql';
const out = {};
async function q(name, query) {
  try {
    const r = await fetch(G, { method: 'POST', headers: { 'User-Agent': UA, 'Content-Type': 'application/json', 'Accept-Language': 'nl-NL' }, body: JSON.stringify({ query }) });
    const t = await r.text();
    out[name] = { status: r.status, body: t.slice(0, 60000) };
  } catch (e) { out[name] = { err: e.message }; }
}
await q('boom', '{categoryList{id children{id name url_key url_path children{id name url_key product_count}}}}');
await q('aanb', '{categoryList(filters:{name:{match:"Aanbiedingen"}}){id name url_key product_count children{id name url_key product_count}}}');
await q('typ', '{__type(name:"SimpleProduct"){fields{name type{name kind ofType{name}}}}}');
await q('typ2', '{__type(name:"ConfigurableProduct"){fields{name}}}');
await q('qfields', '{__schema{queryType{fields{name args{name}}}}}');
try { const r = await fetch('https://www.hoogvliet.com/aanbiedingen', { headers: { 'User-Agent': UA } }); const t = await r.text(); out.html = { status: r.status, title: (t.match(/<title>[^<]*/) || [])[0], len: t.length }; } catch (e) { out.html = { err: e.message }; }
fs.writeFileSync('probe/hv-1.json', JSON.stringify(out, null, 1));
