#!/usr/bin/env python3
"""Geanimeerde reel (1080x1920, 30 fps) met aanbiedingen of tips, op de maat van het vaste deuntje.

Versie 2 (29 nov 2026): alles valt op de beat (122 bpm, drop na 1,97 s), flits en schok op de drop,
tekst die woord voor woord inploft, getallen die optellen, bewegende achtergrond, en optioneel een
telefoon met een echte schermopname van de site die meescrollt.

Gebruik:
  python3 reel.py deals.json uit.mp4 [--deuntje audio/deuntje.m4a] [--merk boodschappen|bespaarvriend|stroomwekker]
  python3 reel.py --uit-tekst vandaag.json aanbiedingen uit.mp4 ...   (leest de social-tekst van boodschappenvergelijk.nl)

Tip-reel:
  {"haak": {"boven": "LET OP", "groot": "Korte haak", "onder": "één zin context",
            "getal": 32, "eenheid": "DAGEN"},          # getal/eenheid optioneel: telt op in de opbouw
   "items": [{"punt": "..."}, ...],                     # 2-3 punten, max. ~15 woorden
   "scherm": "pad/naar/schermopname.png",               # optioneel, gemaakt met tools/schermopname.py
   "slot": {"kop": "...", "site": "bespaarvriend.nl", "onder": "..."}}
Deal-reel:
  {"haak": optioneel, "items": [{"winkel": "Dirk", "product": "...", "prijs": 3.99, "was": 12.35}, ...],
   "slot": {"getal": 7117, "regel": "aanbiedingen van 10 supermarkten", "site": "boodschappenvergelijk.nl"}}

Alleen gegevens uit de data; niets wordt verzonnen.
"""
import json, math, os, random, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
BPM = 122; BEAT = 60 / BPM; BAR = 4 * BEAT
MAX_DUUR = 28.0   # seconden (Instagram: reels van 15-30 s doen het beter)          # zelfde tempo als audio/muziek.py; drop op BAR
HIER = os.path.dirname(os.path.abspath(__file__))
F = lambda n: os.path.join(HIER, "fonts", n)
KOP = F("barlow-condensed-latin-700-normal.ttf")
KOP6 = F("barlow-condensed-latin-600-normal.ttf")
TXT = F("atkinson-hyperlegible-latin-700-normal.ttf")
TXT4 = F("atkinson-hyperlegible-latin-400-normal.ttf")

MERKEN = {
    "boodschappen": dict(bg1=(16, 136, 82), bg2=(4, 48, 29), kaart=(244, 247, 241), ink=(20, 35, 27), geel=(255, 210, 63), naam="BOODSCHAPPENVERGELIJK.NL", site="boodschappenvergelijk.nl"),
    "bespaarvriend": dict(bg1=(16, 136, 82), bg2=(4, 48, 29), kaart=(244, 247, 241), ink=(20, 35, 27), geel=(255, 210, 63), naam="BESPAARVRIEND", site="bespaarvriend.nl"),
    "stroomwekker": dict(bg1=(30, 62, 110), bg2=(8, 18, 36), kaart=(244, 246, 250), ink=(15, 35, 64), geel=(255, 200, 30), naam="STROOMWEKKER", site="stroomwekker.eu"),
}
_fc = {}
def font(p, s):
    k = (p, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(p, max(8, int(s)))
    return _fc[k]

def eur(x): return "€ " + f"{x:.2f}".replace(".", ",")
def clamp(x): return max(0.0, min(1.0, x))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_inout(x): return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
def ease_back(x, s=1.9): x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def ease_in(x): return x ** 3
def kick(t):
    """0..1, piek op elke tel na de drop (voor pulsen op de basdrum)."""
    if t < BAR: return 0.0
    return math.exp(-((t - BAR) % BEAT) * 9)

def wrap(d, tekst, pad, maxb, start, minmaat=40, maxregels=3):
    """Zo groot mogelijk lettertype waarbij de tekst in maxregels past; anders afkappen met …"""
    maat = start
    while maat >= minmaat:
        f = font(pad, maat); regels, cur = [], ""
        for w in [x for x in tekst.replace("\n", " ").split(" ") if x]:  # NBSP houdt woorden bij elkaar (bv. "€\u00a01,49")
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxb: cur = t
            else:
                if cur: regels.append(cur)
                cur = w
        if cur: regels.append(cur)
        if len(regels) <= maxregels and all(d.textlength(r, font=f) <= maxb for r in regels): return f, regels
        maat -= 4
    f = font(pad, minmaat); regels = regels[:maxregels]
    while regels and d.textlength(regels[-1] + "…", font=f) > maxb and " " in regels[-1]: regels[-1] = regels[-1].rsplit(" ", 1)[0]
    if regels: regels[-1] = regels[-1].rstrip(",.;:") + "…"
    return f, regels

def tekst_c(d, xy, t, f, fill, anchor="mm", stroke=0, sfill=None):
    d.text(xy, t, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)

def pop_laag(img, laag, cx, cy, schaal, hoek=0.0, alpha=1.0):
    """Plak een RGBA-laag geschaald/gedraaid rond (cx, cy)."""
    if schaal <= 0.01 or alpha <= 0.01: return
    l = laag
    if abs(schaal - 1) > 0.005: l = l.resize((max(1, int(l.width * schaal)), max(1, int(l.height * schaal))), Image.BICUBIC)
    if abs(hoek) > 0.1: l = l.rotate(hoek, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = l.getchannel("A").point(lambda v: int(v * alpha)); l = l.copy(); l.putalpha(a)
    img.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))

_tl = {}
def tekstlaag(t, f, fill, stroke=0, sfill=None, pad=20, schaduw=False):
    """Tekst als RGBA-laag met vaste hoogte per lettertype (gelijke basislijn, dus woorden springen niet op en neer)."""
    k = (t, f.path, f.size, fill, stroke, sfill, pad, schaduw)
    if k in _tl: return _tl[k]
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    asc, desc = f.getmetrics()
    x0, _, x1, _ = d0.textbbox((0, 0), t, font=f, stroke_width=stroke, anchor="ls")
    b = stroke + pad
    l = Image.new("RGBA", (int(x1 - x0) + 2 * b, asc + desc + 2 * b), (0, 0, 0, 0))
    o = (b - x0, b + asc)
    if schaduw:
        sh = Image.new("RGBA", l.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((o[0] + 6, o[1] + 10), t, font=f, fill=(0, 0, 0, 110), stroke_width=stroke, stroke_fill=(0, 0, 0, 110), anchor="ls")
        l.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(l).text(o, t, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill, anchor="ls")
    if len(_tl) > 4000: _tl.clear()
    _tl[k] = l
    return l

def is_nadruk(w):
    return bool(re.search(r"[\d€%]", w))

class Reel:
    def __init__(s, data, merk):
        s.m = MERKEN[merk]; s.items = data["items"]; s.sl = data.get("slot") or {}; s.data = data
        s.punten = all("punt" in i for i in s.items)
        s.met_was = (not s.punten) and any(i.get("was") for i in s.items)
        for i in s.items:
            if s.punten: i["pct"] = 0; continue
            i["pct"] = round((1 - i["prijs"] / i["was"]) * 100) if i.get("was") and i["was"] > i["prijs"] else 0
        if s.met_was: s.items.sort(key=lambda i: i["pct"])  # beste deal als laatste: spanning tot het eind
        # tijden op de maat: haak = opbouw tot de drop, items op hele tellen
        # rustig genoeg om te lezen (Eriks wens 29 nov 2026): opening blijft na de drop nog 4 tellen staan,
        # een tip ca. 5 s (10 tellen), een deal ca. 3 s (6 tellen), slot ca. 4 s
        s.T_OPEN = BAR + 4 * BEAT
        s.T_HAAK = s.T_OPEN
        s.T_ITEM = 10 * BEAT if s.punten else 6 * BEAT
        s.T_SLOT = 8 * BEAT
        # Eriks keuze 21 dec 2026: reels van 15-30 s krijgen meer weergaven; nooit langer dan MAX_DUUR
        while len(s.items) > 1 and s.T_HAAK + len(s.items) * s.T_ITEM + s.T_SLOT > MAX_DUUR:
            s.items = s.items[1:] if s.met_was else s.items[:-1]   # bij deals valt de minste deal af
            print(f"let op: item weggelaten om onder {MAX_DUUR:.0f} s te blijven", file=sys.stderr)
        s.duur = s.T_HAAK + len(s.items) * s.T_ITEM + s.T_SLOT
        s.scherm = None
        STIJLEN = ["telefoon", "kaarten", "groot"]
        s.stijl = data.get("stijl") or STIJLEN[sum(map(ord, json.dumps(data.get("haak", {})))) % 3]
        if s.stijl not in STIJLEN: s.stijl = "telefoon"
        if s.punten and data.get("scherm") and os.path.exists(data["scherm"]):
            sc = Image.open(data["scherm"]).convert("RGB")
            s.SW = 520; s.SH = 1060
            s.scherm = sc.resize((s.SW, int(sc.height * s.SW / sc.width)), Image.LANCZOS)
            s.telefoon = s.maak_telefoon()
        if s.scherm is None and s.stijl == "groot": s.stijl = "kaarten"   # 'groot' kan niet zonder schermopname
        # achtergrond: verloop + diagonale strepen, groter dan het beeld zodat hij kan schuiven
        g = Image.new("RGB", (W, H + 240)); gd = ImageDraw.Draw(g)
        for y in range(H + 240):
            k = y / (H + 240); c = tuple(int(s.m["bg1"][j] * (1 - k) + s.m["bg2"][j] * k) for j in range(3)); gd.line([(0, y), (W, y)], fill=c)
        st = Image.new("RGBA", g.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        for x in range(-H, W + H, 120): sd.polygon([(x, 0), (x + 48, 0), (x + 48 + H + 240, H + 240), (x + H + 240, H + 240)], fill=(255, 255, 255, 9))
        s.bg = Image.alpha_composite(g.convert("RGBA"), st)
        # zwevende lichtvlekken
        rnd = random.Random(7)
        s.vlekken = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(60, 190), rnd.uniform(25, 70), rnd.uniform(0, 6.28)) for _ in range(14)]
        s.vlek = {}
        for (_, _, r, _, _) in s.vlekken:
            ri = int(r)
            if ri in s.vlek: continue
            v = Image.new("RGBA", (ri * 2 + 80, ri * 2 + 80), (0, 0, 0, 0))
            ImageDraw.Draw(v).ellipse([40, 40, 40 + 2 * ri, 40 + 2 * ri], fill=s.m["geel"] + (24,))
            s.vlek[ri] = v.filter(ImageFilter.GaussianBlur(28))

    def maak_telefoon(s):
        R = 62; bw = 22
        f = Image.new("RGBA", (s.SW + 2 * bw + 40, s.SH + 2 * bw + 60), (0, 0, 0, 0)); fd = ImageDraw.Draw(f)
        sch = Image.new("RGBA", f.size, (0, 0, 0, 0))
        ImageDraw.Draw(sch).rounded_rectangle([20, 40, 20 + s.SW + 2 * bw, 40 + s.SH + 2 * bw], R + bw, fill=(0, 0, 0, 140))
        f.alpha_composite(sch.filter(ImageFilter.GaussianBlur(18)))
        fd.rounded_rectangle([20, 20, 20 + s.SW + 2 * bw, 20 + s.SH + 2 * bw], R + bw, fill=(14, 16, 20), outline=(70, 74, 82), width=4)
        s.tel_off = (20 + bw, 20 + bw)
        m = Image.new("L", (s.SW, s.SH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, s.SW, s.SH], R, fill=255)
        s.tel_masker = m
        return f

    def telefoon_beeld(s, scroll):
        """Telefoon met het scherm op scrollpositie scroll (pixels)."""
        maxs = max(0, s.scherm.height - s.SH)
        y = int(min(maxs, max(0, scroll)))
        sc = s.scherm.crop((0, y, s.SW, y + s.SH)).convert("RGBA"); sc.putalpha(s.tel_masker)
        t = s.telefoon.copy(); t.alpha_composite(sc, s.tel_off)
        # notch
        ImageDraw.Draw(t).rounded_rectangle([t.width / 2 - 70, s.tel_off[1] + 14, t.width / 2 + 70, s.tel_off[1] + 46], 16, fill=(14, 16, 20))
        return t

    def achtergrond(s, t):
        off = int((t * 40) % 120)
        img = s.bg.crop((0, off, W, off + H)).copy()
        for (x, y, r, sp, fase) in s.vlekken:
            yy = (y - t * sp) % (H + 400) - 200; xx = x + math.sin(t * 0.8 + fase) * 40
            v = s.vlek[int(r)]; img.alpha_composite(v, (int(xx - v.width / 2), int(yy - v.height / 2)))
        return img

    def kopbalk(s, img, d, t):
        tekst_c(d, (W / 2, 120), s.m["naam"], font(KOP6, 46), (255, 255, 255, 220))

    # ---------- haak ----------
    def haak(s, img, d, t):
        h = s.data.get("haak") or {}
        t = min(t, BAR - 0.001) if t < s.T_OPEN - 0.25 else BAR - 0.001   # na de drop: opening blijft compleet staan
        drop = seg(t, BAR - 0.12, BAR)
        if s.punten:
            # opbouw: woorden van de haak komen er op de achtste noten in; bij de drop klapt alles groot
            if h.get("boven"):
                a = ease_back(seg(t, 0.0, 0.35)); yb0 = 520
                if h.get("getal") is None:   # bij een haak van 3 regels schuift "boven" mee omhoog, zodat ze niet overlappen
                    f_, r_ = wrap(d, h.get("groot", ""), KOP, 960, 210, 110, 3)
                    yb0 = min(520, 860 - (len(r_) - 1) * f_.size * 0.55 - f_.size * 0.62 - 75)
                pop_laag(img, tekstlaag(h["boven"], font(KOP, 100), s.m["kaart"]), W / 2, yb0, a)
            if h.get("getal") is not None:
                k = ease_out(seg(t, 0.15, BAR - 0.15)); g = int(round(h["getal"] * k))
                schud = math.sin(t * 50) * 8 * seg(t, 0.15, BAR - 0.15) * (1 - seg(t, BAR - 0.3, BAR))
                pop_laag(img, tekstlaag(str(g), font(KOP, 420), s.m["geel"], stroke=10, sfill=s.m["bg2"], schaduw=True), W / 2 + schud, 800, ease_back(seg(t, 0.1, 0.5)))
                if h.get("eenheid"): pop_laag(img, tekstlaag(h["eenheid"], font(KOP, 130), s.m["kaart"]), W / 2, 1060, ease_back(seg(t, 0.35, 0.7)))
                f, regels = wrap(d, h.get("groot", ""), KOP, 960, 120, 80, 2); y0 = 1230
            else:
                f, regels = wrap(d, h.get("groot", ""), KOP, 960, 210, 110, 3)
                y0 = 860 - (len(regels) - 1) * f.size * 0.55
            woorden = [(j, w) for j, r in enumerate(regels) for w in r.split()]
            n = max(1, len(woorden)); stap = min(BEAT / 2, (BAR - 0.5) / n)
            for j, r in enumerate(regels):
                ws = r.split(); fw = f; tot = d.textlength(r, font=fw); x = W / 2 - tot / 2
                for w in ws:
                    idx = woorden.index((j, w)); woorden[idx] = (None, None)
                    a = ease_back(seg(t, 0.3 + idx * stap, 0.3 + idx * stap + 0.25), 2.6)
                    lw = d.textlength(w, font=fw)
                    if a > 0:
                        kleur = s.m["geel"] if (is_nadruk(w) or h.get("getal") is None) else (255, 255, 255)
                        pop_laag(img, tekstlaag(w, fw, kleur, stroke=7, sfill=s.m["bg2"], schaduw=True), x + lw / 2, y0 + j * fw.size * 1.08, a)
                    x += lw + d.textlength(" ", font=fw)
            if h.get("onder"):
                c = ease_out(seg(t, BAR - 0.55, BAR - 0.2))
                f2, r2 = wrap(d, h["onder"], TXT, 900, 58, 44, 2); yb = max(1250, y0 + (len(regels) - 0.5) * f.size * 1.08 + 70)
                for j, r in enumerate(r2): pop_laag(img, tekstlaag(r, f2, (255, 255, 255)), W / 2, yb + j * f2.size * 1.25 + 30 * (1 - c), 1, alpha=c)
            return
        if s.met_was:
            best = max(s.items, key=lambda i: i["pct"])
            boven, groot, onder = h.get("boven", "TOT"), h.get("groot", f"{best['pct']}%"), h.get("onder", "KORTING")
            sub = h.get("sub", f"{len(s.items)} deals van vandaag")
        else:
            goed = min(s.items, key=lambda i: i["prijs"])
            boven, groot, onder = h.get("boven", goed["product"].split()[0].upper() if len(goed["product"]) < 22 else "NU"), h.get("groot", eur(goed["prijs"])), h.get("onder", f"BIJ {goed['winkel'].upper()}")
            sub = h.get("sub", "Check eerst waar het goedkoopst is")
        a = ease_back(seg(t, 0.0, 0.4)); c = ease_out(seg(t, 0.9, 1.3))
        # getal telt op tijdens de opbouw
        m = re.match(r"^(\D*)(\d+)(.*)$", groot.replace("€ ", "€"))
        if m and "%" in groot:
            k = ease_out(seg(t, 0.1, BAR - 0.25)); groot_t = f"{m.group(1)}{int(round(int(m.group(2)) * k))}{m.group(3)}"
        else: groot_t = groot
        schud = math.sin(t * 46) * 7 * seg(t, 0.2, BAR - 0.3) * (1 - drop)
        pop_laag(img, tekstlaag(boven, font(KOP, 120), s.m["kaart"]), W / 2, 640, a)
        fg = font(KOP, 400 if len(groot) <= 4 else 300 if len(groot) <= 6 else 230)
        pop_laag(img, tekstlaag(groot_t, fg, s.m["geel"], stroke=10, sfill=s.m["bg2"], schaduw=True), W / 2 + schud, 900, ease_back(seg(t, 0.1, 0.5)) * (1 + 0.08 * drop), hoek=-4 * a)
        pop_laag(img, tekstlaag(onder, font(KOP, 140), s.m["kaart"]), W / 2, 1170, ease_back(seg(t, 0.3, 0.7)))
        if c > 0: pop_laag(img, tekstlaag(sub, font(TXT, 56), (255, 255, 255)), W / 2, 1330 + 30 * (1 - c), 1.0, alpha=c)

    # ---------- voortgang ----------
    def voortgang(s, d, i, u):
        n = len(s.items); bw = 760; x0 = (W - bw) / 2
        d.rounded_rectangle([x0, 196, x0 + bw, 208], 6, fill=(255, 255, 255, 60))
        d.rounded_rectangle([x0, 196, x0 + bw * (i + seg(u, 0, s.T_ITEM)) / n, 208], 6, fill=s.m["geel"])

    # ---------- één tip ----------
    def punt(s, img, d, t, i, it):
        m = s.m
        inn = ease_out(seg(t, 0, 0.22)); uit = ease_in(seg(t, s.T_ITEM - 0.2, s.T_ITEM))
        dx = (1 - inn) * W * 0.6 - uit * W * 0.9; hoek = (1 - inn) * -6 + uit * 6
        s.voortgang(d, i, t)
        met_scherm = s.scherm is not None
        # nummer-badge
        bl = Image.new("RGBA", (190, 190), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
        bd.ellipse([8, 8, 182, 182], fill=m["geel"], outline=m["bg2"], width=8)
        bd.text((95, 98), str(i + 1), font=font(KOP, 120), fill=m["ink"], anchor="mm")
        by = 320 if met_scherm else 470
        pop_laag(img, bl, W / 2 + dx, by, ease_back(seg(t, 0, 0.3), 2.4) * (1 + 0.06 * kick(t + s.T_HAAK + i * s.T_ITEM)), hoek=hoek * 3)
        # tekst woord voor woord
        maxr = 4 if met_scherm else 6; start = 78 if met_scherm else 104
        fp, regels = wrap(d, it["punt"], TXT, 940, start, 52, maxr)
        lh = fp.size * 1.2; y0 = by + 150 + lh / 2
        alle = sum(len(r.split()) for r in regels); stap = min(0.09, 1.0 / max(1, alle)); idx = 0
        for j, r in enumerate(regels):
            tot = d.textlength(r, font=fp); x = W / 2 - tot / 2
            for w in r.split():
                a = ease_back(seg(t, 0.15 + idx * stap, 0.15 + idx * stap + 0.22), 2.2); idx += 1
                lw = d.textlength(w, font=fp)
                if a > 0:
                    kleur = m["geel"] if is_nadruk(w) else (255, 255, 255)
                    pop_laag(img, tekstlaag(w, fp, kleur, schaduw=True), x + lw / 2 + dx, y0 + j * lh, a, hoek=hoek)
                x += lw + d.textlength(" ", font=fp)

    def woorden(s, img, d, t, regels, fp, x_mid, y0, lh, kleur, nadruk, dx=0, hoek=0, start=0.15):
        """Tekst woord voor woord laten inploffen (gecentreerd rond x_mid)."""
        alle = sum(len(r.split()) for r in regels); stap = min(0.09, 1.0 / max(1, alle)); idx = 0
        for j, r in enumerate(regels):
            tot = d.textlength(r, font=fp); x = x_mid - tot / 2
            for w in r.split():
                a = ease_back(seg(t, start + idx * stap, start + idx * stap + 0.22), 2.2); idx += 1
                lw = d.textlength(w, font=fp)
                if a > 0:
                    pop_laag(img, tekstlaag(w, fp, nadruk if is_nadruk(w) else kleur), x + lw / 2 + dx, y0 + j * lh, a, hoek=hoek)
                x += lw + d.textlength(" ", font=fp)

    def badge(s, nr, rand):
        bl = Image.new("RGBA", (190, 190), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
        bd.ellipse([8, 8, 182, 182], fill=s.m["geel"], outline=rand, width=8)
        bd.text((95, 98), str(nr), font=font(KOP, 120), fill=s.m["ink"], anchor="mm")
        return bl

    def punt_kaart(s, img, d, t, i, it):
        """Stijl 'kaarten': elke tip op een grote kaart die afwisselend van links en rechts binnenkomt."""
        m = s.m; kant = 1 if i % 2 == 0 else -1
        inn = ease_out(seg(t, 0, 0.28)); uit = ease_in(seg(t, s.T_ITEM - 0.2, s.T_ITEM))
        dx = kant * (1 - inn) * W - kant * uit * W; hoek = kant * (2.5 - 5 * inn * 0.5) * (1 - uit)
        s.voortgang(d, i, t)
        geel = i % 2 == 1
        achter, inkt, nadruk = (m["geel"], m["ink"], m["bg2"]) if geel else (m["kaart"], m["ink"], m["bg1"])
        fp, regels = wrap(d, it["punt"], TXT, 800, 96, 56, 6); lh = fp.size * 1.22
        kh = int(len(regels) * lh + 330); kaart = Image.new("RGBA", (960, kh + 30), (0, 0, 0, 0)); kd = ImageDraw.Draw(kaart)
        sch = Image.new("RGBA", kaart.size, (0, 0, 0, 0)); ImageDraw.Draw(sch).rounded_rectangle([14, 26, 954, kh + 26], 60, fill=(0, 0, 0, 120))
        kaart.alpha_composite(sch.filter(ImageFilter.GaussianBlur(14)))
        kd.rounded_rectangle([0, 0, 940, kh], 60, fill=achter)
        kaart.alpha_composite(s.badge(i + 1, m["bg2"] if geel else m["bg1"]) if not geel else s.badge(i + 1, m["bg2"]), (60, 50))
        cy = 960
        pop_laag(img, kaart, W / 2 + dx, cy, 0.9 + 0.1 * inn, hoek=hoek)
        top = cy - (kh + 30) / 2
        if inn > 0.6 and uit < 0.05:
            s.woorden(img, d, t, regels, fp, W / 2 + 10, top + 290 + lh / 2, lh, inkt, nadruk, dx=dx, start=0.25)

    def punt_banier(s, img, d, t, i, it):
        """Stijl 'groot': grote telefoon bovenin, tip in een gele balk eronder."""
        m = s.m
        inn = ease_back(seg(t, 0, 0.3), 1.5); uit = ease_in(seg(t, s.T_ITEM - 0.18, s.T_ITEM))
        s.voortgang(d, i, t)
        fp, regels = wrap(d, it["punt"], TXT, 860, 76, 50, 4); lh = fp.size * 1.2
        bh = int(len(regels) * lh + 120); y_top = 1440
        ban = Image.new("RGBA", (1000, bh + 30), (0, 0, 0, 0)); bd = ImageDraw.Draw(ban)
        sch = Image.new("RGBA", ban.size, (0, 0, 0, 0)); ImageDraw.Draw(sch).rounded_rectangle([10, 22, 990, bh + 22], 44, fill=(0, 0, 0, 130))
        ban.alpha_composite(sch.filter(ImageFilter.GaussianBlur(14)))
        bd.rounded_rectangle([0, 0, 980, bh], 44, fill=m["geel"])
        sy = 1 - uit
        pop_laag(img, ban, W / 2, y_top + (bh + 30) / 2 + (1 - clamp(inn)) * 500 + uit * 600, 1.0)
        pop_laag(img, s.badge(i + 1, m["bg2"]), 150, y_top - 10 + uit * 600, ease_back(seg(t, 0.1, 0.4), 2.4))
        if sy > 0.95:
            s.woorden(img, d, t, regels, fp, W / 2 + 10, y_top + 60 + lh / 2, lh, m["ink"], m["bg2"], start=0.3)

    def telefoon_laag(s, img, u, cy0=1440, schaal=0.86):
        """Telefoon onderin tijdens alle tips; scrollt per tip een stuk verder."""
        n = len(s.items); tot_t = n * s.T_ITEM
        inn = ease_back(seg(u, 0, 0.5), 1.4)
        maxs = max(0, s.scherm.height - s.SH)
        doel = min(maxs, s.scherm.height * 0.62)
        # per tip: eerst stil, dan vloeiend verder scrollen (zoals iemand die door de pagina bladert)
        i = min(n - 1, int(u // s.T_ITEM)); v = (u - i * s.T_ITEM) / s.T_ITEM
        pos = (i + ease_inout(clamp((v - 0.35) / 0.55))) / n * doel
        tel = s.telefoon_beeld(pos)
        cy = cy0 + (1 - inn) * 900
        pop_laag(img, tel, W / 2, cy, schaal, hoek=-2.5 * (1 - inn))

    def deal(s, img, d, t, i, it):
        m = s.m; n = len(s.items)
        inn = ease_out(seg(t, 0, 0.25)); uit = ease_in(seg(t, s.T_ITEM - 0.2, s.T_ITEM))
        dx = (1 - inn) * W * 0.9 - uit * W * 0.9
        tekst_c(d, (W / 2, 250), f"DEAL {i + 1} VAN {n}" if s.met_was else f"{i + 1} / {n}", font(KOP6, 52), m["geel"])
        bw = 760; x0 = (W - bw) / 2
        d.rounded_rectangle([x0, 300, x0 + bw, 314], 7, fill=(255, 255, 255, 60))
        d.rounded_rectangle([x0, 300, x0 + bw * (i + seg(t, 0, s.T_ITEM)) / n, 314], 7, fill=m["geel"])
        kaart = Image.new("RGBA", (920, 1080), (0, 0, 0, 0)); kd = ImageDraw.Draw(kaart)
        kd.rounded_rectangle([12, 22, 920, 1080], 56, fill=(0, 0, 0, 70))
        kd.rounded_rectangle([0, 0, 900, 1060], 56, fill=m["kaart"])
        fw = font(KOP, 68); wb = kd.textlength(it["winkel"].upper(), font=fw) + 80
        kd.rounded_rectangle([60, 60, 60 + wb, 160], 50, fill=m["bg1"])
        kd.text((60 + wb / 2, 110), it["winkel"].upper(), font=fw, fill=(255, 255, 255), anchor="mm")
        # productnaam max. 2 regels, zodat de kortingsbadge er nooit overheen valt
        fp, regels = wrap(kd, it["product"], TXT, 780, 84, 50, 2)
        y = 230
        for r in regels: kd.text((60, y), r, font=fp, fill=m["ink"]); y += fp.size * 1.18
        sch = 1 + 0.015 * kick(t + s.T_HAAK + i * s.T_ITEM)
        pop_laag(img, kaart, W / 2 + dx, 400 + 540, sch)
        ky = 400
        if it.get("was"):
            fwas = font(KOP6, 110); wt = eur(it["was"]); wx, wy = 140 + dx, ky + 640
            d.text((wx, wy), wt, font=fwas, fill=(120, 130, 125), anchor="lm")
            L = d.textlength(wt, font=fwas); k = ease_out(seg(t, 0.3, 0.55))
            if k > 0: d.line([(wx - 10, wy + 4), (wx - 10 + (L + 20) * k, wy - 6)], fill=(214, 40, 40), width=12)
        p = ease_back(seg(t, BEAT, BEAT + 0.35))      # nieuwe prijs ploft erin op tel 2
        if p > 0:
            pl = tekstlaag(eur(it["prijs"]), font(KOP, 250), m["ink"])
            pop_laag(img, pl, 80 + dx + 60 + pl.width / 2 - 20, ky + 860, p)
        if it.get("pct"):
            b = ease_back(seg(t, 2 * BEAT, 2 * BEAT + 0.35), 2.4)   # badge op tel 3
            if b > 0:
                bl = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
                bd.ellipse([10, 10, 290, 290], fill=m["geel"], outline=m["ink"], width=8)
                bd.text((150, 150), f"-{it['pct']}%", font=font(KOP, 112), fill=m["ink"], anchor="mm")
                pop_laag(img, bl, 830 + dx, ky + 640, b * (1 + 0.05 * kick(t + s.T_HAAK + i * s.T_ITEM)), hoek=12 - 24 * b + 12)

    # ---------- slot ----------
    def slot(s, img, d, t):
        m = s.m; sl = s.sl
        a = ease_back(seg(t, 0, 0.35), 1.6)
        getal = sl.get("getal")
        if s.scherm is not None:
            # telefoon schuift naar het midden en scrollt terug naar boven (logo van de site)
            u = ease_inout(seg(t, 0, 0.6)); eind = max(0, s.scherm.height - s.SH)
            tel = s.telefoon_beeld(min(eind, s.scherm.height * 0.62) * (1 - u))
            c0, s0 = (860, 0.98) if s.stijl == "groot" else (1440, 0.86)
            pop_laag(img, tel, W / 2, c0 + (1040 - c0) * u, s0 + (0.68 - s0) * u, hoek=3 * u)
            f, regels = wrap(d, sl.get("kop", "Lees het hele verhaal"), KOP, 940, 130, 80, 2)
            for j, r in enumerate(regels): pop_laag(img, tekstlaag(r, f, m["geel"], stroke=6, sfill=m["bg2"], schaduw=True), W / 2, 300 + j * f.size * 1.05, a)
            yp, yo = 1560, 1720
        elif getal:
            k = ease_out(seg(t, 0.05, 1.3)); g = int(getal * k)
            pop_laag(img, tekstlaag(f"{g:,}".replace(",", "."), font(KOP, 300), m["geel"], stroke=8, sfill=m["bg2"], schaduw=True), W / 2, 640, 0.6 + 0.4 * a)
            if sl.get("regel"):
                f, regels = wrap(d, sl["regel"], TXT, 900, 64, 44, 2)
                for j, r in enumerate(regels): pop_laag(img, tekstlaag(r, f, (255, 255, 255)), W / 2, 830 + j * f.size * 1.2, 1, alpha=clamp(a))
            yp, yo = 1120, 1300
        else:
            f, regels = wrap(d, sl.get("kop", "Bekijk ze allemaal"), KOP, 940, 150, 80, 3)
            for j, r in enumerate(regels): pop_laag(img, tekstlaag(r, f, m["geel"], schaduw=True), W / 2, 700 - (len(regels) - 1) * f.size * 0.55 + j * f.size * 1.1, a)
            yp, yo = 1120, 1300
        b = ease_back(seg(t, 2 * BEAT, 2 * BEAT + 0.4))
        if b > 0:
            site = sl.get("site", m["site"]); fs = font(KOP, 96); L = d.textlength(site, font=fs) + 110
            pil = Image.new("RGBA", (int(L) + 20, 190), (0, 0, 0, 0)); pd = ImageDraw.Draw(pil)
            pd.rounded_rectangle([0, 0, L, 170], 85, fill=m["geel"]); pd.text((L / 2, 85), site, font=fs, fill=m["ink"], anchor="mm")
            pop_laag(img, pil, W / 2, yp, b * (1 + 0.04 * kick(t + 1)))
        c = ease_out(seg(t, 3 * BEAT, 3 * BEAT + 0.3))
        if c > 0:
            onder = sl.get("onder", "Gratis · zonder reclame")
            if s.scherm is None: pop_laag(img, tekstlaag(onder, font(TXT, 58), (255, 255, 255)), W / 2, yo, 1, alpha=c); yo += 90
            pop_laag(img, tekstlaag("link in bio", font(TXT4, 50), (255, 255, 255)), W / 2, yo, 1, alpha=c * 0.9)

    def frame(s, t):
        img = s.achtergrond(t); d = ImageDraw.Draw(img); s.kopbalk(img, d, t)
        if t < s.T_HAAK: s.haak(img, d, t)
        else:
            u = t - s.T_HAAK; i = int(u // s.T_ITEM)
            if i < len(s.items):
                if not s.punten: s.deal(img, d, u - i * s.T_ITEM, i, s.items[i])
                elif s.stijl == "kaarten": s.punt_kaart(img, d, u - i * s.T_ITEM, i, s.items[i])
                elif s.stijl == "groot":
                    s.telefoon_laag(img, u, cy0=860, schaal=0.98)
                    s.punt_banier(img, d, u - i * s.T_ITEM, i, s.items[i])
                else:
                    if s.scherm is not None: s.telefoon_laag(img, u)
                    s.punt(img, d, u - i * s.T_ITEM, i, s.items[i])
            else: s.slot(img, d, u - len(s.items) * s.T_ITEM)
        # flits op de drop (het beeld zelf pulseert niet mee: Eriks wens 29 nov 2026)
        fl = 1 - seg(t, BAR, BAR + 0.18) if t >= BAR - 0.02 else 0
        if fl > 0: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * fl))))
        return img.convert("RGB")

    def render(s, uit, deuntje=None):
        tmp = uit + ".stil.mp4"
        p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
        for k in range(int(s.duur * FPS)): p.stdin.write(s.frame(k / FPS).tobytes())
        p.stdin.close(); p.wait()
        if deuntje and os.path.exists(deuntje):
            # deuntje = 8 maten; is de reel langer, dan loopt hij door met maat 2-8 (zonder de opbouw opnieuw)
            e = 8 * BAR
            fc = (f"[1:a]atrim=0:{e:.4f},asetpts=PTS-STARTPTS[a0];"
                  f"[1:a]atrim={BAR:.4f}:{e:.4f},asetpts=PTS-STARTPTS[a1];[a1]asplit=2[a2][a3];"
                  f"[a0][a2][a3]concat=n=3:v=0:a=1,afade=t=out:st={s.duur - 1.0:.2f}:d=1.0,volume=-2dB[a]")
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", tmp, "-i", deuntje, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                            "-c:a", "aac", "-b:a", "128k", "-t", f"{s.duur:.2f}", "-movflags", "+faststart", uit], check=True)
            os.remove(tmp)
        else: os.replace(tmp, uit)

def uit_tekst(post):
    """Leest de deals uit de social-tekst van boodschappenvergelijk.nl (data/social/vandaag.json)."""
    items = []
    for r in post["tekst"].splitlines():
        m = re.match(r"\s*\S+\s+([^:]+):\s+(.+?)\s+(?:voor\s+)?€\s*([\d.,]+)(?:\s+\(was\s+€\s*([\d.,]+)\))?\s*$", r)
        if m:
            num = lambda x: float(x.replace(".", "").replace(",", ".")) if x else None
            items.append({"winkel": m.group(1).strip(), "product": m.group(2).strip(), "prijs": num(m.group(3)), "was": num(m.group(4))})
    m = re.search(r"alle (\d+) aanbiedingen van (\d+) supermarkten", post["tekst"])
    slot = {"getal": int(m.group(1)), "regel": f"aanbiedingen van {m.group(2)} supermarkten, vergeleken"} if m else {"kop": "Waar is jouw lijst het goedkoopst?"}
    if not m: slot["onder"] = "Gratis · zonder reclame"
    return {"items": items, "slot": slot}

if __name__ == "__main__":
    a = sys.argv[1:]; deun = None; merk = "boodschappen"; roadtrip = False
    if "--roadtrip" in a:   # Eriks keuze 10 dec 2026: de EuroRoadRules-muziek (108 bpm) onder alle reels
        a.remove("--roadtrip"); roadtrip = True
        BPM = 108; BEAT = 60 / BPM; BAR = 4 * BEAT
    if "--deuntje" in a: i = a.index("--deuntje"); deun = a[i + 1]; del a[i:i + 2]
    if "--merk" in a: i = a.index("--merk"); merk = a[i + 1]; del a[i:i + 2]
    if a[0] == "--uit-tekst":
        post = next(p for p in json.load(open(a[1]))["posts"] if p["soort"] == a[2]); data = uit_tekst(post); uit = a[3]
    else: data = json.load(open(a[0])); uit = a[1]
    if not data["items"]: sys.exit("geen items gevonden")
    r = Reel(data, merk)
    if roadtrip:
        wav = uit + ".muziek.wav"
        subprocess.run([sys.executable, os.path.join(HIER, "..", "audio", "muziek_roadtrip.py"), f"{r.duur:.2f}", wav, "11", "am"], check=True, stdout=subprocess.DEVNULL)
        r.render(uit, None)
        tmp = uit + ".v.mp4"; os.replace(uit, tmp)
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{r.duur:.2f}", "-movflags", "+faststart", uit], check=True)
        os.remove(tmp); os.remove(wav)
    else: r.render(uit, deun)
    print(uit, f"{r.duur:.1f}s", len(data["items"]), "items")
