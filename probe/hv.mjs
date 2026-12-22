import fs from 'node:fs';
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36';
const G = 'https://www.hoogvliet.com/graphql';
const out = {};
async function q(name, query) {
  try {
    const r = await fetch(G, { method: 'POST', headers: { 'User-Agent': UA, 'Content-Type': 'application/json', 'Accept-Language': 'nl-NL' }, body: JSON.stringify({ query }) });
    out[name] = { status: r.status, body: (await r.text()).slice(0, 30000) };
  } catch (e) { out[name] = { err: e.message }; }
}
const P = f => `{categoryList(filters:{ids:{eq:"772"}}){products(pageSize:5,currentPage:1){total_count page_info{total_pages} items{${f}}}}}`;
await q('basis', P('sku name url_key sub_title_attributes{volume unit} price_range{minimum_price{regular_price{value} final_price{value} discount{amount_off percent_off}}} categories{name}'));
await q('datum', P('sku special_price special_from_date special_to_date new_from_date'));
await q('discount', P('sku discount_label'));
await q('pmd', P('sku promotion_meta_data{korting_label promotie_beschrijving}'));
await q('mpp', P('sku meta_promotion_price{value} meta_original_price{value}'));
await q('link', P('sku product_link first_child_product_link'));
await q('promo', P('sku promotion{label description valid_from valid_to}'));
await q('pagina2', `{categoryList(filters:{ids:{eq:"772"}}){products(pageSize:500,currentPage:1){total_count page_info{total_pages} items{sku}}}}`);
await q('products772', `{products(filter:{category_id:{eq:"772"}},pageSize:5){total_count items{sku name price_range{minimum_price{regular_price{value} final_price{value}}}}}}`);
fs.writeFileSync('probe/hv-2.json', JSON.stringify(out, null, 1));
