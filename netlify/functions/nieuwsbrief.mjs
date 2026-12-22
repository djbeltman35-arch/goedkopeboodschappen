// Nieuwsbrief: elke ochtend (wie "dagelijks" koos) of elke maandag (wie "wekelijks" koos) de beste aanbiedingen.
// Aanmelden gaat via /api/email (met bevestigingsmail); afmelden met één klik onderaan elke mail.
// Aanbiedingen uit /data/aanbiedingen.json van de site. Alleen de supermarkten die iemand gekozen heeft (geen keuze = alle).
// Maximaal MAX_PER_DAG mails per dag (gratis Brevo-plan: 300 per dag; meldingen over je lijst gaan voor, zie MAX_MELDINGEN); de rest gaat de volgende keer.
import { getStore } from '@netlify/blobs';
import { verbind, bericht, opmaak, esc } from '../mail.mjs';

const NAMEN = { ah: 'Albert Heijn', jumbo: 'Jumbo', lidl: 'Lidl', aldi: 'Aldi', plus: 'PLUS', dirk: 'Dirk', hoogvliet: 'Hoogvliet', dekamarkt: 'DekaMarkt', poiesz: 'Poiesz', spar: 'SPAR', vomar: 'Vomar' };
const eur = v => '€ ' + v.toFixed(2).replace('.', ',');
const vandaag = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Amsterdam' }).format(new Date());
const weekdag = () => new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Amsterdam', weekday: 'short' }).format(new Date());
// Geen non-food in de nieuwsbrief: mensen willen boodschappen.
const GEEN = /^(Huishouden|Verzorging|Drogisterij|Non-food|Overig)/i;

// De beste aanbiedingen: grootste korting eerst, per winkel hoogstens 3, liefst acties die vandaag beginnen.
export function besteAanbiedingen(offers, winkels, n = 12) {
  const dag = vandaag();
  const mag = o => (!winkels?.length || winkels.includes(o.s)) && o.was > o.p && o.p > 0 && (!o.t || o.t >= dag) && (!o.v || o.v <= dag) && !GEEN.test(o.c || '');
  const pct = o => 1 - o.p / o.was;
  const lijst = offers.filter(mag).filter(o => pct(o) >= 0.2 && pct(o) < 0.9)
    .sort((a, b) => ((b.v === dag) - (a.v === dag)) * 0.1 + pct(b) - pct(a));
  const per = {}, uit = [];
  const gezien = new Set();
  for (const o of lijst) {
    const k = o.s + ' ' + String(o.n).toLowerCase().split(/\s+/).slice(0, 3).join(' ');  // geen "Hak Witte bonen" én "Hak Witte bonen 4-pack"
    if (gezien.has(k) || (per[o.s] || 0) >= 3) continue;
    gezien.add(k); per[o.s] = (per[o.s] || 0) + 1; uit.push(o); if (uit.length >= n) break;
  }
  return uit;
}

export default async (req, context) => {
  const site = Netlify.env.get('URL') || context?.site?.url || 'https://boodschappenvergelijk.nl';
  const user = Netlify.env.get('GMAIL_USER'), pass = Netlify.env.get('GMAIL_APP_PASSWORD');
  if (!user || !pass) return new Response('mail niet ingesteld');
  const max = +(Netlify.env.get('MAX_PER_DAG') || 120);
  const offers = (await (await fetch(`${site}/data/aanbiedingen.json`)).json()).offers || [];
  const dag = vandaag(), maandag = weekdag() === 'Mon';
  const store = getStore('email'), { blobs } = await store.list();
  let c = null, n = 0;
  try {
    for (const { key } of blobs) {
      if (n >= max) break;
      if (!key.startsWith('t-')) continue;
      const a = await store.get(key, { type: 'json' }).catch(() => null);
      if (!a?.bevestigd || !a.nieuws || a.nieuwsVerstuurd === dag) continue;
      if (a.nieuws === 'week' && !maandag) continue;
      const lijst = besteAanbiedingen(offers, a.winkels);
      if (lijst.length < 3) continue;
      const uit = `${site}/api/email?uit=${a.token}`;
      const kop = a.nieuws === 'dag' ? 'De beste aanbiedingen van vandaag' : 'De beste aanbiedingen van deze week';
      // Onderwerp met de topper, zodat de mail in de inbox elke dag anders (en interessanter) is.
      // Elke dag een andere topper in het onderwerp, met een wisselende zin.
      // Sleutel = merk (eerste woord), zonder winkel: dus geen "Hertog" van AH en de dag erna "Hertog" van Jumbo.
      // Merken die de afgelopen 14 mails al in het onderwerp stonden, worden overgeslagen. Ook nieuwe abonnees
      // krijgen niet allemaal dezelfde: we draaien per dag door de beste kandidaten.
      const sleutel = o => String(o.n).toLowerCase().replace(/^(ah|jumbo|plus|g'woon|1 de beste)\s+/, '').split(/\s+/)[0];
      const gehad = Array.isArray(a.topGehad) ? a.topGehad.map(String) : [];
      const gehadMerk = new Set(gehad.map(k => k.includes(' ') ? k.split(' ')[1] : k));  // oude sleutels waren "winkel merk woord"
      const dagNr = Math.floor(Date.parse(dag) / 864e5);
      const vers = lijst.filter(o => !gehadMerk.has(sleutel(o)));
      const kandidaten = (vers.length ? vers : lijst).slice(0, 6);
      const top = kandidaten[dagNr % kandidaten.length], kort = t => t.length > 38 ? t.slice(0, 36).replace(/\s+\S*$/, '') + '…' : t;
      const pc = Math.round((1 - top.p / top.was) * 100), winkel = NAMEN[top.s] || top.s, naam = kort(String(top.n)), rest = lijst.length - 1;
      const zinnen = [
        `${naam} −${pc}% bij ${winkel} + ${rest} andere aanbiedingen`,
        `Vandaag: ${naam} voor ${eur(top.p)} bij ${winkel}`,
        `${pc}% korting op ${naam} (${winkel}) en meer`,
        `${rest + 1} toppers van vandaag, o.a. ${naam}`,
        `Bij ${winkel}: ${naam} van ${eur(top.was)} voor ${eur(top.p)}`,
        `Besparen vandaag: ${naam} −${pc}%`,
        `Deze ${rest + 1} aanbiedingen wil je niet missen`,
      ];
      const onderwerp = zinnen[(dagNr + gehad.length) % zinnen.length];
      lijst.splice(lijst.indexOf(top), 1); lijst.unshift(top);  // de topper uit het onderwerp ook bovenaan in de mail
      const naarWeek = a.nieuws === 'dag' ? `${site}/api/email?week=${a.token}` : '';
      const regel = o => `${o.n}${o.sz ? ` (${o.sz})` : ''}: ${NAMEN[o.s] || o.s} ${eur(o.p)}, was ${eur(o.was)} (-${Math.round((1 - o.p / o.was) * 100)}%)${o.lbl ? `, ${o.lbl}` : ''}`;
      const tekst = `${kop}\n\n` + lijst.map(o => '- ' + regel(o)).join('\n') +
        `\n\nAlle aanbiedingen vergeleken: ${site}/aanbiedingen/?bron=nieuwsbrief${naarWeek ? `\n\nLiever 1× per week? ${naarWeek}` : ''}\n\nGeen nieuwsbrief meer? Meld je af: ${uit}\n\nBoodschappenvergelijk is gratis. Supermarkten betalen ons niet. De prijs aan de kassa is leidend.`;
      const html = opmaak({
        titel: kop,
        inhoud: `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="font-size:15px">` +
          lijst.map(o => `<tr><td style="padding:9px 0;border-bottom:1px solid #e1e7dc"><a href="${esc(`${site}/?q=${encodeURIComponent(o.n)}&bron=nieuwsbrief`)}" style="color:#1e2a22;text-decoration:none"><b>${esc(o.n)}</b></a>${o.sz ? ` <span style="color:#5d6a61">${esc(o.sz)}</span>` : ''}<br><span style="color:#5d6a61;font-size:13px">${esc(NAMEN[o.s] || o.s)}${o.lbl ? ' · ' + esc(o.lbl) : ''}${o.t ? ' · t/m ' + esc(o.t.slice(8, 10) + '-' + o.t.slice(5, 7)) : ''}</span></td>` +
            `<td align="right" style="padding:9px 0 9px 10px;border-bottom:1px solid #e1e7dc;white-space:nowrap"><b>${eur(o.p)}</b><br><span style="color:#5d6a61;font-size:13px;text-decoration:line-through">${eur(o.was)}</span> <span style="color:#c4381f;font-size:13px;font-weight:bold">-${Math.round((1 - o.p / o.was) * 100)}%</span></td></tr>`).join('') +
          `</table>`,
        knop: 'Alle aanbiedingen vergelijken', knopUrl: `${site}/aanbiedingen/?bron=nieuwsbrief`,
        voet: `Je krijgt dit omdat je je hebt aangemeld voor de nieuwsbrief (${a.nieuws === 'dag' ? 'dagelijks' : 'wekelijks'}). ${naarWeek ? `<a href="${esc(naarWeek)}" style="color:#0e7c4a;font-weight:bold">Liever 1× per week?</a> · ` : ''}<a href="${esc(uit)}" style="color:#5d6a61">Afmelden</a>. Boodschappenvergelijk is gratis. Supermarkten betalen ons niet. De prijs aan de kassa is leidend.`,
      });
      if (!c) c = await verbind({ user, pass });
      try {
        await c.stuur(bericht({ van: process.env.MAIL_FROM || user, vanNaam: 'Boodschappenvergelijk.nl', antwoordAan: 'info@boodschappenvergelijk.nl', aan: a.email, onderwerp, tekst, html, afmelden: uit }));
        a.nieuwsVerstuurd = dag; a.topGehad = [...gehad, sleutel(top)].slice(-14); await store.setJSON(key, a); n++;
      } catch (e) { console.log('nieuwsbrief mislukt', e.message); try { await c.reset(); } catch {} }
    }
  } finally { if (c) await c.sluit(); }
  return new Response(`${n} nieuwsbrieven verstuurd`);
};

// Elke ochtend om 07:40 (Nederlandse wintertijd).
export const config = { schedule: '40 6 * * *' };
