/* Weekbudget-planner (/weekbudget/): kiest avondmaaltijden die samen, als hele verpakkingen, binnen een weekbudget passen.
   Het rekendeel (WB) draait ook in node, voor de voorbeeldtabel die scripts/weekbudget.py in de pagina zet. */
const WB = (() => {
  // D = {w:[winkel-id], i:[[naam, [per winkel: [pak,...] of 0]]], m:[maaltijd], o:[[ingr, hoeveelheid p.p. per week]]}
  // pak = [prijs, inhoud, naam, maat, link, los (minimaal te kopen kg) of 0, gewone prijs of 0, aantal voor de actie of 0]
  const KIND = 0.65;
  function kies(pakken, q) {
    let b = null;
    for (const p of pakken) {
      let n, k, stuk = p[0];
      if (p[5] && q < p[1]) { n = 1; k = Math.round(p[0] / p[1] * Math.min(p[1], Math.max(q, p[5])) * 100) / 100; stuk = p[0]; }
      else {
        n = Math.max(1, Math.ceil(q / p[1] - 0.05));
        if (p[7] > n) stuk = p[6];           // actie geldt pas bij meer stuks: dan de gewone prijs
        k = n * stuk;
      }
      if (!b || k < b.k - 1e-9) b = { k, n, stuk, p };
    }
    return b;
  }
  function nodig(D, ms, porties, dagontbijt) {
    const s = new Map();
    for (const m of ms) for (const [i, q] of m.i) s.set(i, (s.get(i) || 0) + q * porties);
    if (dagontbijt) for (const [i, q] of D.o) s.set(i, (s.get(i) || 0) + q * porties);
    return s;
  }
  function kosten(D, s, w, max = Infinity) {
    let t = 0;
    for (const [i, q] of s) { const p = D.i[i][1][w]; if (!p) return Infinity; t += kies(p, q).k; if (t > max) return Infinity; }
    return t;
  }
  const masker = (D, ingr, wins) => { let x = 0; for (const w of wins) if (ingr.every(i => D.i[i][1][w])) x |= 1 << w; return x; };
  const bits = x => { let n = 0; while (x) { x &= x - 1; n++; } return n; };
  function goedkoopst(D, ms, o, max) {
    const s = nodig(D, ms, o.porties, o.ontbijt); let b = [-1, max ?? Infinity];
    for (const w of o.winkels) { const t = kosten(D, s, w, b[1]); if (t < b[1]) b = [w, t]; }
    return b;
  }
  function pool(D, o) {
    const basis = o.ontbijt ? masker(D, D.o.map(x => x[0]), o.winkels) : -1;
    return D.m.map(m => ({ ...m, x: masker(D, m.i.map(a => a[0]), o.winkels) & basis })).filter(m => m.x && o.mag(m));
  }
  /* o: {budget, dagen, porties, ontbijt, winkels:[index], mag:fn, rnd:fn, vast:[maaltijden die moeten blijven]} */
  function plan(D, o) {
    const rnd = o.rnd || Math.random, P = pool(D, o);
    if (P.length < o.dagen) return { fout: "keus", aantal: P.length };
    const minW = Math.min(3, o.winkels.length), nS = new Set(P.map(m => m.t)).size, perSoort = Math.max(2, Math.ceil(o.dagen / 3), nS < 4 ? Math.ceil(o.dagen / nS) + 1 : 0);
    const past = (ms, m, w, streng) => { if (ms.some(a => a.s === m.s)) return false; let x = m.x, n = 1; for (const a of ms) { x &= a.x; if (a.t === m.t) n++; } return bits(x) >= w && (!streng || n <= perSoort); };
    const hus = P.map(m => [rnd(), m]).sort((a, b) => a[0] - b[0]).map(a => a[1]);
    let ms = [];
    for (const [w, st] of [[minW, 1], [minW, 0], [1, 0]]) for (const m of hus) if (ms.length < o.dagen && past(ms, m, w, st)) ms.push(m);
    if (ms.length < o.dagen) return { fout: "keus", aantal: P.length };
    let [w, t] = goedkoopst(D, ms, o);
    for (let r = 0; t > o.budget && r < 40; r++) {
      const goed = []; let best = null;
      for (let i = 0; i < ms.length; i++) {
        const rest = ms.filter((_, j) => j !== i);
        for (const m of P) {
          if (m.s === ms[i].s || !past(rest, m, 1, 1)) continue;
          const n = [...rest.slice(0, i), m, ...rest.slice(i)], [w2, t2] = goedkoopst(D, n, o, best ? Math.max(best[2], o.budget + .001) : t);
          if (w2 < 0) continue;
          if (t2 <= o.budget) goed.push([n, w2, t2]);
          if (!best || t2 < best[2]) best = [n, w2, t2];
        }
      }
      const k = goed.length ? goed[Math.floor(rnd() * goed.length)] : best;
      if (!k || k[2] >= t - .001) break;
      [ms, w, t] = k;
    }
    return { ms, w, t, past: t <= o.budget };
  }
  /* Eén gerecht vervangen door een ander dat ook binnen het budget past (of anders niet duurder is). */
  function ander(D, o, ms, i, gehad) {
    const rnd = o.rnd || Math.random, P = pool(D, o), rest = ms.filter((_, j) => j !== i), [, nu] = goedkoopst(D, ms, o);
    const c = P.filter(m => !ms.some(a => a.s === m.s) && !gehad.has(m.s)).map(m => [rnd(), m]).sort((a, b) => a[0] - b[0]);
    for (const [, m] of c) { const n = [...rest.slice(0, i), m, ...rest.slice(i)], [w, t] = goedkoopst(D, n, o, Math.max(o.budget, nu) + .001); if (w >= 0) return n; }
    return null;
  }
  function lijst(D, ms, o, w) { return [...nodig(D, ms, o.porties, o.ontbijt)].map(([i, q]) => ({ naam: D.i[i][0], q, ...kies(D.i[i][1][w], q) })).sort((a, b) => b.k - a.k); }
  return { KIND, kies, nodig, kosten, goedkoopst, plan, ander, lijst, pool };
})();
if (typeof document !== "undefined") (() => {
  const $ = i => document.getElementById(i), form = $("wbform"); if (!form) return;
  const eur = v => "€ " + v.toFixed(2).replace(".", ","), h = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const lees = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d } catch (e) { return d } }, zet = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch (e) { } };
  const gc = (p, t) => { try { window.goatcounter && goatcounter.count({ path: "weekbudget/" + p, title: t, event: true }) } catch (e) { } };
  const STD = { b: 100, v: 2, k: 0, d: 7, o: false, w: "", f: [] };
  const klem = (v, a, b, d) => { v = Math.round(+v); return Number.isFinite(v) ? Math.min(b, Math.max(a, v)) : d };
  let K = { ...STD, ...lees("weekbudget", {}) }, D = null, ms = null, gehad = new Set();
  const sp = new URLSearchParams(location.search);
  if (sp.has("b")) { K.b = sp.get("b"); if (sp.has("v")) { K.v = sp.get("v"); K.k = sp.get("k") || 0 } history.replaceState(null, "", location.pathname) }
  K.b = klem(K.b, 20, 250, 100); K.v = klem(K.v, 1, 8, 2); K.k = klem(K.k, 0, 8, 0); K.d = klem(K.d, 3, 7, 7); if (!Array.isArray(K.f)) K.f = [];
  const porties = () => K.v + K.k * WB.KIND;
  // Drie groepen. Binnen "vlees, vis of vega" en "soort gerecht" is het of-of; dieetwensen gelden allemaal tegelijk.
  const DIER = { kip: m => m.d.includes("kip"), rund: m => m.d.includes("rund"), varken: m => m.d.includes("varken"), vis: m => m.d.includes("vis"), vega: m => !m.d.length };
  const SOORT = ["pasta", "rijst", "aardappel", "oven", "wereld", "soep", "salade"];
  const F = { vegan: m => m.l.includes("vg"), gv: m => m.l.includes("gv"), lv: m => m.l.includes("lv"), halal: m => m.l.includes("hl"), koosjer: m => m.l.includes("ks"), arm: m => m.k <= 550, eiwit: m => m.l.includes("ew"), geenvarken: m => !m.d.includes("varken"), geenvis: m => !m.d.includes("vis"), snel: m => m.tijd <= 30 };
  const mag = f => { const d = f.filter(x => DIER[x]), s = f.filter(x => SOORT.includes(x)), r = f.filter(x => F[x]); return m => (!d.length || d.some(x => DIER[x](m))) && (!s.length || s.includes(m.t)) && r.every(x => F[x](m)) };
  K.f = K.f.filter(x => DIER[x] || SOORT.includes(x) || F[x]);
  const EMO = { pasta: "🍝", rijst: "🍛", aardappel: "🥔", oven: "🥘", wereld: "🌍", soep: "🍲", salade: "🥗" };
  const MIN = { v: 1, k: 0, d: 3 }, MAX = { v: 8, k: 8, d: 7 };
  function toon() {
    $("wbb").value = K.b; $("wbbt").textContent = K.b; $("wbb").style.setProperty("--p", (K.b - 20) / 2.3 + "%");
    const pp = K.b / (K.v + K.k); $("wbpp").textContent = `${eur(pp)} per persoon per week`;
    for (const x of ["v", "k", "d"]) { $("wb" + x).textContent = K[x]; form.querySelector(`[data-st="${x}-"]`).disabled = K[x] <= MIN[x]; form.querySelector(`[data-st="${x}+"]`).disabled = K[x] >= MAX[x] }
    $("wbo").checked = K.o; $("wbw").value = K.w; if ($("wbw").selectedIndex < 0) { K.w = ""; $("wbw").value = "" }
    form.querySelectorAll("[data-f]").forEach(b => b.setAttribute("aria-pressed", K.f.includes(b.dataset.f)));
    $("wbfn").textContent = K.w ? ": " + $("wbw").selectedOptions[0].textContent : "";
    $("wbwis").hidden = !K.f.length;
    if (D) { const n = D.m.filter(mag(K.f)).length; $("wbtel").textContent = K.f.length ? `${n} ${n === 1 ? "gerecht past" : "gerechten passen"} bij je keuze` : `Keuze uit ${n} gerechten` }
    zet("weekbudget", K);
  }
  function opties() {
    const uit = new Set(lees("winkels-uit", []) || []);
    let win = D.w.map((s, i) => i).filter(i => K.w ? D.w[i] === K.w : !uit.has(D.w[i]));
    const geen = !win.length; if (geen) win = D.w.map((s, i) => i);
    return { geen, budget: K.b, dagen: K.d, porties: porties(), ontbijt: K.o, winkels: win, mag: mag(K.f) };
  }
  const wn = w => D.n[w];
  function teken() {
    const o = opties(), s = WB.nodig(D, ms, o.porties, o.ontbijt), r = o.winkels.map(w => [w, WB.kosten(D, s, w)]).filter(a => a[1] < Infinity).sort((a, b) => a[1] - b[1]);
    const el = $("wbuit"); if (!r.length) { ms = null; return maak() }
    const [w, t] = r[0], over = K.b - t, L = WB.lijst(D, ms, o, w), wie = `${K.v} ${K.v === 1 ? "volwassene" : "volwassenen"}` + (K.k ? ` en ${K.k} ${K.k === 1 ? "kind" : "kinderen"}` : "");
    const eters = K.v + K.k;
    el.innerHTML = `<div class="wbsom ${over < 0 ? "wbte" : ""}"><p class="wbkop">${over >= 0 ? "✓ Past binnen je budget" : "Dit budget is net te krap"}</p><p class="wbtot"><b>${eur(t)}</b> bij <b>${h(wn(w))}</b></p>
<p>${over >= 0 ? `Je houdt <b>${eur(over)}</b> over van € ${K.b}.` : `Dit is het voordeligste menu dat we vonden: <b>${eur(-over)}</b> boven je budget.${K.d > 3 ? " Kies minder dagen" : ""}${K.f.length || K.w ? (K.d > 3 ? " of" : " Kies") + " minder wensen" : ""}${K.d > 3 || K.f.length || K.w ? "." : ""}`} ${ms.length} avondmaaltijden voor ${wie}${K.o ? ", plus ontbijt en lunch" : ""}.</p>
<button type="button" class="btn wbop" id="wbop">🛒 Zet alles op mijn lijst</button> <button type="button" class="btn-line wbnw" id="wbnw">🔄 Ander menu</button></div>
<h2>Je weekmenu</h2><ol class="wbmenu">${ms.map((m, i) => `<li>${m.f ? `<img src="/maaltijden-foto/${m.s}-kaart${m.f > 1 ? "-s" : ""}.${m.f > 1 ? "webp" : "jpg"}" alt="" width="96" height="72" loading="lazy" decoding="async">` : `<span class="wbg" aria-hidden="true">${EMO[m.t] || "🍽️"}</span>`}<div><a href="/maaltijden/${m.s}/">${h(m.n)}</a><span class="sub">${m.tijd} min · ${m.k} kcal p.p.</span></div><button type="button" class="btn-line wban" data-an="${i}" aria-label="Ander gerecht dan ${h(m.n)}">🔄<span> Ander</span></button></li>`).join("")}</ol><p class="note" id="wbmeld" role="status"></p>
<details class="subblok"><summary><h2 class="subnaam">Boodschappenlijst bij ${h(wn(w))} (${L.length})</h2></summary><div class="subin"><div class="tblwrap"><table class="ptable"><tbody>${L.map(x => `<tr><td>${h(x.naam)}<span class="sub"><a href="${h(x.p[4])}" rel="nofollow noopener" target="_blank" data-out="${D.w[w]}">${h(x.p[2])}</a>${x.p[3] ? " · " + h(x.p[3]) : ""}${x.n > 1 ? ` · ${x.n}x` : ""}${x.p[7] && x.n >= x.p[7] ? " · aanbieding" : ""}</span></td><td class="p">${eur(x.k)}</td></tr>`).join("")}</tbody><tfoot><tr><td><b>Totaal</b></td><td class="p"><b>${eur(t)}</b></td></tr></tfoot></table></div><p class="note">Hele verpakkingen, zoals aan de kassa. Olie, zout, kruiden en andere voorraadkastspullen tellen niet mee. Recepten schrijven soms iets extra's voor "naar wens"; dat staat er niet bij.</p></div></details>
${o.geen ? '<p class="note">Van de supermarkten die jij hebt aangevinkt, vinden we online te weinig prijzen voor een compleet menu. Daarom zie je hier de andere supermarkten.</p>' : ""}
${r.length > 1 ? `<details class="subblok" open><summary><h2 class="subnaam">Zelfde menu per supermarkt</h2></summary><div class="subin"><div class="tblwrap"><table class="ptable"><tbody>${r.map(([x, p], i) => `<tr${i ? "" : ' class="win"'}><td><b>${i + 1}. ${h(wn(x))}</b></td><td class="p">${eur(p)}</td><td class="p">${i ? "+ " + eur(p - t) : "goedkoopst"}</td></tr>`).join("")}</tbody></table></div><p class="note">Supermarkten waar we niet alle ingrediënten online vinden, staan er niet bij.</p></div></details>` : ""}
${K.f.includes("halal") || K.f.includes("koosjer") ? `<p class="note">Kies bij vlees en kip een product met ${K.f.includes("halal") ? "een halal-keurmerk" : "een hechsjer"}. Wij letten alleen op de ingrediënten van het recept.</p>` : ""}${K.f.includes("gv") || K.f.includes("lv") ? '<p class="note">Heb je een allergie of coeliakie? Controleer altijd het etiket, ook van sauzen, bouillon en kruiden.</p>' : ""}`;
    el.dataset.w = w; zet("weekbudget-menu", { s: ms.map(m => m.s) });
  }
  function maak(scrol) {
    const o = opties(), p = WB.plan(D, o); gehad = new Set();
    if (p.fout) { ms = null; $("wbuit").innerHTML = `<div class="panel"><p style="margin:0"><b>Met deze wensen vinden we te weinig gerechten.</b> Zet een wens uit of kies een andere supermarkt${K.o ? ", of zet ontbijt en lunch uit" : ""}.</p></div>` }
    else { ms = p.ms; teken() }
    if (scrol) $("wbuit").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth", block: "start" });
  }
  // Na een aanpassing: past het huidige menu nog, dan alleen de prijzen bijwerken; anders een nieuw menu zoeken.
  let tm; const gewijzigd = () => { toon(); if (!D) return; clearTimeout(tm); tm = setTimeout(() => {
    const o = opties(), ok = ms && ms.length === K.d && ms.every(o.mag) && WB.goedkoopst(D, ms, o)[1] <= K.b; ok ? teken() : maak() }, 250) };
  $("wbb").addEventListener("input", e => { K.b = +e.target.value; gewijzigd() });
  $("wbo").addEventListener("change", e => { K.o = e.target.checked; gewijzigd() });
  $("wbw").addEventListener("change", e => { K.w = e.target.value; gewijzigd() });
  form.addEventListener("click", e => { const s = e.target.closest("[data-st]"), f = e.target.closest("[data-f]");
    if (s) { const x = s.dataset.st[0]; K[x] = Math.min(MAX[x], Math.max(MIN[x], K[x] + (s.dataset.st[1] === "+" ? 1 : -1))); gewijzigd() }
    if (f) { const x = f.dataset.f; K.f = K.f.includes(x) ? K.f.filter(a => a !== x) : [...K.f, x]; gewijzigd() }
    if (e.target.closest("#wbwis")) { K.f = []; gewijzigd() } });
  form.addEventListener("submit", e => { e.preventDefault(); if (D) { maak(true); gc("maak", "Weekbudget: menu gemaakt") } });
  $("wbuit").addEventListener("click", e => {
    const an = e.target.closest("[data-an]");
    if (e.target.closest("#wbnw")) { maak(true); gc("ander-menu", "Weekbudget: ander menu") }
    else if (an) { const i = +an.dataset.an; gehad.add(ms[i].s); const n = WB.ander(D, opties(), ms, i, gehad);
      if (n) { ms = n; teken(); $("wbuit").querySelector(`[data-an="${i}"]`)?.focus({ preventScroll: true }) } else { gehad.clear(); $("wbmeld").textContent = "Er past geen ander gerecht binnen je budget. Verhoog het budget een beetje." } }
    else if (e.target.closest("#wbop")) {
      const b = $("wbop"), w = +$("wbuit").dataset.w, o = opties(), q = lees("lijst-erbij", []) || [], et = K.v + K.k;
      const nw = new Map();
      for (const x of WB.lijst(D, ms, o, w)) { const los = x.p[5] && x.n === 1, a = nw.get(x.p[4]);
        if (a) { if (los) a.p = Math.round((a.p + x.k) * 100) / 100; else a.q = (a.q || 1) + x.n; continue }
        nw.set(x.p[4], { s: D.w[w], n: x.p[2], sz: x.p[3], p: los ? x.k : Math.round(x.stuk * 100) / 100, u: x.p[4], r: 1, term: x.naam.toLowerCase(), m: "weekbudget", ...(x.n > 1 ? { q: x.n } : {}) }) }
      for (const [u, a] of nw) if (!q.some(b => b.u === u)) q.push(a);
      for (const m of ms) q.push({ u: "maal:" + m.s, maal: { slug: m.s, n: m.n, k: m.k, pp: et } });
      try { localStorage.setItem("lijst-erbij", JSON.stringify(q)); gc("op-lijst", "Weekbudget: op lijst"); b.textContent = "✓ Op je lijst"; location.href = "/#lijst" } catch (x) { b.textContent = "Bewaren lukt niet in deze browser" }
    }
  });
  toon();
  fetch(form.dataset.src).then(r => { if (!r.ok) throw 0; return r.json() }).then(d => {
    D = d; toon(); const v = lees("weekbudget-menu", null)?.s || [], oud = v.map(s => D.m.find(m => m.s === s)).filter(Boolean), o = opties();
    if (oud.length === K.d && oud.every(o.mag) && WB.goedkoopst(D, oud, o)[1] <= K.b) { ms = oud; teken() } else maak();
  }).catch(() => { $("wbuit").innerHTML = '<div class="panel"><p style="margin:0">De prijzen konden niet laden. Controleer je internet en open de pagina opnieuw. Of bekijk het <a href="/maaltijden/weekmenu/">goedkope weekmenu</a>.</p></div>' });
})();
