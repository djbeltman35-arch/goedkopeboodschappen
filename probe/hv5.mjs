import fs from 'node:fs';
const G = 'https://www.hoogvliet.com/graphql';
const uit = [];
for (let page = 1; page <= 6; page++) {
  const r = await fetch(G, { method: 'POST', headers: { 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json' }, body: JSON.stringify({ query: `{categoryList(filters:{ids:{eq:"772"}}){products(pageSize:200,currentPage:${page}){page_info{total_pages} items{sku name price_range{minimum_price{regular_price{value} final_price{value}}} custom_attributesV2{items{code ... on AttributeValue{value}}}}}}}` }) });
  const d = await r.json(); const pr = d.data.categoryList[0].products;
  for (const it of pr.items) { const m = it.custom_attributesV2.items.find(a => a.code === 'metadata'); if (!m) continue; const j = JSON.parse(m.value); if (j.valid_to < '2026-12-22') continue; delete j.icoontjes; uit.push({ sku: it.sku, pr: it.price_range.minimum_price, ...j }); }
  if (page >= pr.page_info.total_pages) break;
}
fs.writeFileSync('probe/hv-5.json', JSON.stringify(uit, null, 0));
