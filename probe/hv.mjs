import fs from 'node:fs';
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36';
const G = 'https://www.hoogvliet.com/graphql';
const out = {};
async function q(name, query, max = 8000) {
  try {
    const r = await fetch(G, { method: 'POST', headers: { 'User-Agent': UA, 'Content-Type': 'application/json', 'Accept-Language': 'nl-NL' }, body: JSON.stringify({ query }) });
    const t = await r.text(); out[name] = { status: r.status, body: max ? t.slice(0, max) : JSON.parse(t) };
  } catch (e) { out[name] = { err: e.message }; }
}
const P = (f, n = 3) => `{categoryList(filters:{ids:{eq:"772"}}){products(pageSize:${n},currentPage:1){items{sku ${f}}}}}`;
await q('cav2', P('custom_attributesV2{items{code ... on AttributeValue{value} ... on AttributeSelectedOptions{selected_options{label value}}}}'));
await q('desc', P('short_description{html} description{html} meta_title meta_description'));
await q('pmd_all', P('promotion_meta_data{korting_label promotie_beschrijving} sub_title_attributes{volume unit}', 500), 0);
for (let p = 1; p <= 3; p++) await q('alle' + p, `{categoryList(filters:{ids:{eq:"772"}}){products(pageSize:500,currentPage:${p}){items{sku name url_key categories{name} price_range{minimum_price{regular_price{value} final_price{value}}}}}}}`, 0);
fs.writeFileSync('probe/hv-3.json', JSON.stringify(out));
