#!/usr/bin/env python3
"""Reels met echte foto's en filmpjes (Pexels, gratis licentie), op het vaste deuntje (122 bpm).

Drie stijlen (10 dec 2026, voor afwisseling naast reel.py):
  film      - beeldvullende videoclips (of foto's met beweging), grote tekst onderin, flits-overgang op de tel
  foto      - foto's met langzame zoom (Ken Burns), tekst op een witte kaart die omhoog schuift
  polaroid  - foto's als polaroids die op de maat op de merkachtergrond neerploffen, tekst op de polaroid

Gebruik: python3 fotoreel.py data.json uit.mp4 --merk bespaarvriend|boodschappen|stroomwekker [--deuntje audio/deuntje.m4a]
data.json:
  {"stijl": "film", "haak": {"boven": "LET OP", "groot": "Korte haak"},
   "items": [{"punt": "...", "beeld": "media/v123.mp4"}, ...],   # beeld: .mp4 of .jpg
   "haakbeeld": "media/p1.jpg",
   "slot": {"kop": "...", "site": "...", "onder": "..."}}
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel import (W, H, FPS, MAX_DUUR, BEAT, BAR, KOP, KOP6, TXT, TXT4, MERKEN, font, seg, clamp, ease_out, ease_inout,
                  ease_back, ease_in, wrap, pop_laag, tekstlaag, is_nadruk, kick, Reel)


class Bron:
    """Levert beelden 1080x1920 voor een clip of foto, frame voor frame (op volgorde)."""
    def __init__(s, pad, duur, ken=0, maat=(W, H)):
        s.pad, s.duur, s.ken, s.maat = pad, duur, ken, maat
        s.video = pad.lower().endswith(".mp4"); s.p = None; s.laatste = None
        if not s.video:
            im = Image.open(pad).convert("RGB")
            # iets groter dan het beeld voor zoom/pan
            bw, bh = int(maat[0] * 1.18), int(maat[1] * 1.18)
            k = max(bw / im.width, bh / im.height)
            im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
            l, t = (im.width - bw) // 2, (im.height - bh) // 2
            s.groot = im.crop((l, t, l + bw, t + bh))

    def start(s):
        if s.video and s.p is None:
            mw, mh = s.maat
            dur = s.duur + 1.0
            vf = f"scale={mw}:{mh}:force_original_aspect_ratio=increase,crop={mw}:{mh},fps={FPS},eq=saturation=1.08:contrast=1.04"
            s.p = subprocess.Popen(["ffmpeg", "-nostdin", "-loglevel", "error", "-ss", "0.5", "-t", f"{dur:.2f}", "-i", s.pad, "-vf", vf,
                                    "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

    def frame(s, u):
        """u = seconden sinds het begin van dit beeld."""
        mw, mh = s.maat
        if s.video:
            s.start(); n = mw * mh * 3
            buf = s.p.stdout.read(n)
            if len(buf) == n: s.laatste = Image.frombytes("RGB", (mw, mh), buf)
            im = s.laatste
            z = 1.0 + 0.05 * clamp(u / max(1, s.duur))     # lichte zoom ook op video
            if z > 1.001:
                cw, ch = int(mw / z), int(mh / z); im = im.crop(((mw - cw) // 2, (mh - ch) // 2, (mw - cw) // 2 + cw, (mh - ch) // 2 + ch)).resize((mw, mh), Image.BILINEAR)
            return im
        k = ease_inout(clamp(u / max(0.1, s.duur)))
        bw, bh = s.groot.size
        z = 1.0 + 0.12 * k if s.ken % 2 == 0 else 1.12 - 0.12 * k          # in- of uitzoomen
        cw = int(bw / (1.18 * z)); ch = int(bh / (1.18 * z))
        richting = [(1, 0), (-1, 0), (0, 1), (0, -1)][s.ken % 4]
        vx = (bw - cw) / 2 + richting[0] * (bw - cw) / 2 * (k - 0.5) * 1.6
        vy = (bh - ch) / 2 + richting[1] * (bh - ch) / 2 * (k - 0.5) * 1.6
        vx = max(0, min(bw - cw, vx)); vy = max(0, min(bh - ch, vy))
        return s.groot.crop((int(vx), int(vy), int(vx) + cw, int(vy) + ch)).resize((mw, mh), Image.BILINEAR)

    def stop(s):
        if s.p:
            try: s.p.stdout.close(); s.p.kill(); s.p.wait()
            except Exception: pass
            s.p = None


def verloop(alpha_boven, alpha_onder, start=0.0, kleur=(0, 0, 0)):
    a = np.zeros((H, 1), dtype=np.float32)
    y = np.linspace(0, 1, H).reshape(H, 1)
    k = np.clip((y - start) / max(0.001, 1 - start), 0, 1)
    a = alpha_boven + (alpha_onder - alpha_boven) * k ** 1.4
    arr = np.zeros((H, W, 4), dtype=np.uint8); arr[..., 0], arr[..., 1], arr[..., 2] = kleur
    arr[..., 3] = (np.repeat(a, W, axis=1) * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


class FotoReel:
    def __init__(s, data, merk):
        s.m = MERKEN[merk]; s.data = data; s.items = data["items"]; s.sl = data.get("slot") or {}
        s.stijl = data.get("stijl", "film")
        s.T_HAAK = BAR + 4 * BEAT; s.T_ITEM = 10 * BEAT; s.T_SLOT = 8 * BEAT
        while len(s.items) > 1 and s.T_HAAK + len(s.items) * s.T_ITEM + s.T_SLOT > MAX_DUUR:   # max 28 s (21 dec 2026)
            s.items = s.items[:-1]; print(f"let op: beeld weggelaten om onder {MAX_DUUR:.0f} s te blijven", file=sys.stderr)
        s.duur = s.T_HAAK + len(s.items) * s.T_ITEM + s.T_SLOT
        s.bg = Reel({"items": [{"punt": "x"}]}, merk)                       # merkachtergrond (voor polaroid)
        s.donker_onder = verloop(0.10, 0.88, 0.35)
        top = np.zeros((H, W, 4), dtype=np.uint8); yy = np.linspace(1, 0, 420) ** 2 * 0.55
        top[:420, :, 3] = (np.repeat(yy.reshape(-1, 1), W, axis=1) * 255).astype(np.uint8); s.toplaag = Image.fromarray(top, "RGBA")
        s.donker_vol = Image.new("RGBA", (W, H), (0, 0, 0, 120))
        # bronnen: haak + per item + slot (slot hergebruikt het haakbeeld, maar nieuwe lezer)
        hb = data.get("haakbeeld") or s.items[0]["beeld"]
        pm = (W, H) if s.stijl != "polaroid" else (820, 900)
        s.bronnen = [Bron(hb, s.T_HAAK, 0, pm)] + [Bron(it["beeld"], s.T_ITEM, i + 1, pm) for i, it in enumerate(s.items)] + [Bron(hb, s.T_SLOT, 3, pm)]
        s.polaroids = {}

    # ---------- gedeeld ----------
    def merkpil(s, img, a=1.0):
        f = font(KOP6, 44); t = s.m["naam"]; d0 = ImageDraw.Draw(img)
        L = d0.textlength(t, font=f) + 70
        pil = Image.new("RGBA", (int(L) + 4, 84), (0, 0, 0, 0)); pd = ImageDraw.Draw(pil)
        pd.rounded_rectangle([0, 0, L, 80], 40, fill=s.m["bg2"] + (215,)); pd.text((L / 2, 41), t, font=f, fill=(255, 255, 255), anchor="mm")
        pop_laag(img, pil, W / 2, 130, 1, alpha=a)

    def voortgang(s, img, i, u, y=200):
        d = ImageDraw.Draw(img); n = len(s.items); bw = 640; x0 = (W - bw) / 2
        d.rounded_rectangle([x0, y, x0 + bw, y + 10], 5, fill=(255, 255, 255, 90))
        d.rounded_rectangle([x0, y, x0 + bw * (i + seg(u, 0, s.T_ITEM)) / n, y + 10], 5, fill=s.m["geel"])

    def woorden(s, img, d, t, regels, fp, x_mid, y0, lh, kleur, nadruk, start=0.15, stroke=0, sfill=None, schaduw=True):
        alle = sum(len(r.split()) for r in regels); stap = min(0.08, 0.9 / max(1, alle)); idx = 0
        for j, r in enumerate(regels):
            tot = d.textlength(r, font=fp); x = x_mid - tot / 2
            for w in r.split():
                a = ease_back(seg(t, start + idx * stap, start + idx * stap + 0.22), 2.2); idx += 1
                lw = d.textlength(w, font=fp)
                if a > 0: pop_laag(img, tekstlaag(w, fp, nadruk if is_nadruk(w) else kleur, stroke=stroke, sfill=sfill, schaduw=schaduw), x + lw / 2, y0 + j * lh, a)
                x += lw + d.textlength(" ", font=fp)

    def haaktekst(s, img, d, t, y_mid=1180, groot=170):
        h = s.data.get("haak") or {}
        tt = t if t < BAR else BAR - 0.001
        if h.get("boven"):
            fb = font(KOP, 76); L = d.textlength(h["boven"], font=fb) + 70
            pil = Image.new("RGBA", (int(L) + 4, 120), (0, 0, 0, 0)); pd = ImageDraw.Draw(pil)
            pd.rounded_rectangle([0, 0, L, 110], 22, fill=s.m["geel"]); pd.text((L / 2, 57), h["boven"], font=fb, fill=s.m["ink"], anchor="mm")
            f, regels = wrap(d, h.get("groot", ""), KOP, 960, groot, 100, 3)
            yb = y_mid - (len(regels) - 1) * f.size * 0.54 - f.size * 0.55 - 80
            pop_laag(img, pil, W / 2, yb, ease_back(seg(tt, 0.0, 0.35), 2.0), hoek=-3)
        f, regels = wrap(d, h.get("groot", ""), KOP, 960, groot, 100, 3)
        y0 = y_mid - (len(regels) - 1) * f.size * 0.54
        alle = sum(len(r.split()) for r in regels); stap = min(BEAT / 2, (BAR - 0.6) / max(1, alle)); idx = 0
        for j, r in enumerate(regels):
            tot = d.textlength(r, font=f); x = W / 2 - tot / 2
            for w in r.split():
                a = ease_back(seg(tt, 0.35 + idx * stap, 0.35 + idx * stap + 0.25), 2.6); idx += 1
                lw = d.textlength(w, font=f)
                if a > 0:
                    kleur = s.m["geel"] if (j == len(regels) - 1 or is_nadruk(w)) else (255, 255, 255)
                    pop_laag(img, tekstlaag(w, f, kleur, stroke=6, sfill=(0, 0, 0), schaduw=True), x + lw / 2, y0 + j * f.size * 1.08, a)
                x += lw + d.textlength(" ", font=f)
        if h.get("onder"):
            c = ease_out(seg(tt, BAR - 0.5, BAR - 0.15))
            f2, r2 = wrap(d, h["onder"], TXT, 900, 56, 42, 2); yb = y0 + (len(regels) - 0.4) * f.size * 1.08 + 40
            for j, r in enumerate(r2): pop_laag(img, tekstlaag(r, f2, (255, 255, 255), schaduw=True), W / 2, yb + j * f2.size * 1.25 + 30 * (1 - c), 1, alpha=c)

    def sitepil(s, img, d, t, y):
        b = ease_back(seg(t, 2 * BEAT, 2 * BEAT + 0.4))
        if b > 0:
            site = s.sl.get("site", s.m["site"]); fs = font(KOP, 96); L = d.textlength(site, font=fs) + 110
            pil = Image.new("RGBA", (int(L) + 20, 190), (0, 0, 0, 0)); pd = ImageDraw.Draw(pil)
            pd.rounded_rectangle([0, 0, L, 170], 85, fill=s.m["geel"]); pd.text((L / 2, 85), site, font=fs, fill=s.m["ink"], anchor="mm")
            pop_laag(img, pil, W / 2, y, b * (1 + 0.04 * kick(t + 1)))
        c = ease_out(seg(t, 3 * BEAT, 3 * BEAT + 0.3))
        if c > 0:
            pop_laag(img, tekstlaag(s.sl.get("onder", "Gratis · zonder reclame"), font(TXT, 56), (255, 255, 255), schaduw=True), W / 2, y + 160, 1, alpha=c)
            pop_laag(img, tekstlaag("link in bio", font(TXT4, 48), (255, 255, 255), schaduw=True), W / 2, y + 245, 1, alpha=c * 0.9)

    def slotkop(s, img, d, t, y=760, kleur=None):
        a = ease_back(seg(t, 0, 0.35), 1.6)
        f, regels = wrap(d, s.sl.get("kop", "Bekijk het zelf"), KOP, 940, 150, 84, 3)
        for j, r in enumerate(regels):
            pop_laag(img, tekstlaag(r, f, kleur or s.m["geel"], stroke=6, sfill=(0, 0, 0), schaduw=True), W / 2, y - (len(regels) - 1) * f.size * 0.55 + j * f.size * 1.08, a)

    def fase(s, t):
        if t < s.T_HAAK: return 0, t
        u = t - s.T_HAAK; i = int(u // s.T_ITEM)
        if i < len(s.items): return i + 1, u - i * s.T_ITEM
        return len(s.items) + 1, u - len(s.items) * s.T_ITEM

    # ---------- stijl: film ----------
    def frame_film(s, t):
        k, u = s.fase(t)
        img = s.bronnen[k].frame(u).convert("RGBA")
        if k == len(s.items) + 1:   # slot: beeld vervaagt, merkkleur eroverheen
            b = ease_out(seg(u, 0, 0.5))
            img = Image.blend(img, img.filter(ImageFilter.GaussianBlur(18)), b)
            img.alpha_composite(Image.new("RGBA", (W, H), s.m["bg2"] + (int(170 * b),)))
        else:
            img.alpha_composite(s.donker_onder)
        img.alpha_composite(s.toplaag)
        d = ImageDraw.Draw(img); s.merkpil(img)
        if k == 0:
            s.haaktekst(img, d, u, y_mid=1250)
        elif k <= len(s.items):
            i = k - 1; it = s.items[i]; s.voortgang(img, i, u)
            # nummer
            fl = font(KOP, 150); nr = f"{i + 1}"
            a = ease_back(seg(u, 0.05, 0.35), 2.4)
            bl = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
            bd.ellipse([10, 10, 190, 190], fill=s.m["geel"]); bd.text((100, 104), nr, font=fl, fill=s.m["ink"], anchor="mm")
            fp, regels = wrap(d, it["punt"], TXT, 940, 92, 56, 5); lh = fp.size * 1.2
            y0 = 1660 - (len(regels) - 1) * lh
            pop_laag(img, bl, 150, y0 - 170, a * (1 + 0.05 * kick(t)))
            # streep die meegroeit
            g = ease_out(seg(u, 0.1, 0.5)); d.rounded_rectangle([270, y0 - 176, 270 + 520 * g, y0 - 164], 6, fill=s.m["geel"])
            uit = ease_in(seg(u, s.T_ITEM - 0.25, s.T_ITEM))
            if uit < 0.99:
                s.woorden(img, d, u, regels, fp, W / 2, y0, lh, (255, 255, 255), s.m["geel"], start=0.25, stroke=3, sfill=(0, 0, 0))
        else:
            s.slotkop(img, d, u, 700); s.sitepil(img, d, u, 1120)
        return img

    # ---------- stijl: foto ----------
    def frame_foto(s, t):
        k, u = s.fase(t)
        img = s.bronnen[k].frame(u).convert("RGBA")
        # zachte overvloeier van het vorige beeld (eerste 0,45 s)
        if 0 < k and u < 0.45 and s.vorig is not None:
            img = Image.blend(s.vorig.convert("RGBA"), img, ease_inout(u / 0.45))
        if u > s.T_ITEM - 0.5 or k == 0: s.vorig_kandidaat = img
        img.alpha_composite(s.toplaag); d = ImageDraw.Draw(img); s.merkpil(img)
        if k == 0:
            img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 90)))
            d = ImageDraw.Draw(img); s.merkpil(img); s.haaktekst(img, d, u, y_mid=980, groot=180)
        elif k <= len(s.items):
            i = k - 1; it = s.items[i]; s.voortgang(img, i, u)
            fp, regels = wrap(d, it["punt"], TXT, 820, 80, 52, 5); lh = fp.size * 1.22
            kh = int(len(regels) * lh + 150); kw = 960
            inn = ease_out(seg(u, 0.15, 0.6)); uit = ease_in(seg(u, s.T_ITEM - 0.3, s.T_ITEM))
            y_top = 1880 - kh + (1 - inn) * (kh + 200) + uit * (kh + 200)
            kaart = Image.new("RGBA", (kw + 40, kh + 60), (0, 0, 0, 0))
            sch = Image.new("RGBA", kaart.size, (0, 0, 0, 0)); ImageDraw.Draw(sch).rounded_rectangle([20, 34, kw + 20, kh + 34], 48, fill=(0, 0, 0, 120))
            kaart.alpha_composite(sch.filter(ImageFilter.GaussianBlur(16)))
            kd = ImageDraw.Draw(kaart); kd.rounded_rectangle([20, 20, kw + 20, kh + 20], 48, fill=s.m["kaart"] + (245,))
            kd.rounded_rectangle([20, 20, 34, kh + 20], 7, fill=s.m["geel"])
            img.alpha_composite(kaart, (int((W - kw) / 2 - 20), int(y_top - 20)))
            # badge op de rand
            bl = Image.new("RGBA", (170, 170), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
            bd.ellipse([6, 6, 164, 164], fill=s.m["geel"], outline=s.m["kaart"], width=8); bd.text((85, 88), str(i + 1), font=font(KOP, 108), fill=s.m["ink"], anchor="mm")
            pop_laag(img, bl, W / 2, y_top - 4, ease_back(seg(u, 0.45, 0.75), 2.4))
            if inn > 0.85 and uit < 0.05:
                s.woorden(img, d, u, regels, fp, W / 2, y_top + 100 + lh / 2, lh, s.m["ink"], s.m["bg1"], start=0.6, schaduw=False)
        else:
            b = ease_out(seg(u, 0, 0.6))
            img.alpha_composite(Image.new("RGBA", (W, H), s.m["bg2"] + (int(175 * b),)))
            d = ImageDraw.Draw(img); s.merkpil(img); s.slotkop(img, d, u, 720); s.sitepil(img, d, u, 1140)
        return img

    # ---------- stijl: polaroid ----------
    def polaroid(s, k, u, tekst=None):
        foto = s.bronnen[k].frame(u)
        pw, ph = 860, 1160
        p = Image.new("RGBA", (pw + 60, ph + 80), (0, 0, 0, 0))
        sch = Image.new("RGBA", p.size, (0, 0, 0, 0)); ImageDraw.Draw(sch).rectangle([30, 46, pw + 30, ph + 46], fill=(0, 0, 0, 140))
        p.alpha_composite(sch.filter(ImageFilter.GaussianBlur(20)))
        pd = ImageDraw.Draw(p); pd.rectangle([30, 30, pw + 30, ph + 30], fill=(252, 251, 247))
        p.paste(foto.resize((800, 880)), (60, 60))
        return p

    def frame_polaroid(s, t):
        k, u = s.fase(t)
        img = s.bg.achtergrond(t); d = ImageDraw.Draw(img); s.merkpil(img)
        # eerdere polaroids blijven scheef op de stapel liggen
        for j in (range(1, min(k, len(s.items) + 1)) if k <= len(s.items) else []):
            if j in s.polaroids:
                lg, hk, ox = s.polaroids[j]
                pop_laag(img, lg, W / 2 + ox, 930, 0.86, hoek=hk, alpha=0.97)
        if k == 0:
            p = s.polaroid(0, u)
            val = ease_out(seg(u, 0.0, 0.55)); y = -900 + (820 + 900) * val
            pop_laag(img, p, W / 2, y, 0.78, hoek=-6 + 3 * val)
            d = ImageDraw.Draw(img); s.haaktekst(img, d, u, y_mid=1600, groot=150)
        elif k <= len(s.items):
            i = k - 1; it = s.items[i]; s.voortgang(img, i, u)
            p = s.polaroid(k, u)
            hk = [4, -5, 3, -4][i % 4]; ox = [-30, 40, -20, 30][i % 4]
            val = ease_back(seg(u, 0.0, 0.5), 1.3); y = -1000 + (960 + 1000) * clamp(val) + (val - clamp(val)) * 100
            uit = ease_in(seg(u, s.T_ITEM - 0.25, s.T_ITEM))
            sch = 0.98 - 0.12 * uit
            # tekst op de polaroidrand
            pd = ImageDraw.Draw(p)
            fp, regels = wrap(pd, it["punt"], TXT, 800, 64, 44, 3); lh = fp.size * 1.15
            ty = 60 + 880 + (1240 - 60 - 880 - 80) / 2 - (len(regels) - 1) * lh / 2 + 18
            # tekst komt pas na de landing, woord voor woord (op de polaroid zelf)
            alle = sum(len(r.split()) for r in regels); stap = min(0.07, 0.9 / max(1, alle)); idx = 0
            for j, r in enumerate(regels):
                tot = pd.textlength(r, font=fp); x = (860 + 60) / 2 - tot / 2
                for w in r.split():
                    a = clamp(seg(u, 0.55 + idx * stap, 0.55 + idx * stap + 0.15)); idx += 1
                    lw = pd.textlength(w, font=fp)
                    if a > 0:
                        kl = s.m["bg1"] if is_nadruk(w) else s.m["ink"]
                        pd.text((x, ty + j * lh), w, font=fp, fill=kl + (int(255 * a),), anchor="lm")
                    x += lw + pd.textlength(" ", font=fp)
            # nummer-sticker
            st = Image.new("RGBA", (190, 190), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.ellipse([8, 8, 182, 182], fill=s.m["geel"], outline=s.m["bg2"], width=6); sd.text((95, 99), str(i + 1), font=font(KOP, 120), fill=s.m["ink"], anchor="mm")
            p.alpha_composite(st.rotate(-12, resample=Image.BICUBIC), (700, 0))
            pop_laag(img, p, W / 2 + ox * (1 - uit), y + uit * 120, sch, hoek=hk * (0.4 + 0.6 * (1 - clamp(val))) if val < 1 else hk * 0.4, alpha=1 - 0.05 * uit)
            if u > s.T_ITEM - 0.06: s.polaroids[k] = (p, hk * 0.4 + (3 if i % 2 else -3), ox)
        else:
            b = ease_out(seg(u, 0, 0.5))
            img.alpha_composite(Image.new("RGBA", (W, H), s.m["bg2"] + (int(150 * b),)))
            d = ImageDraw.Draw(img); s.merkpil(img); s.slotkop(img, d, u, 760); s.sitepil(img, d, u, 1180)
        return img

    def frame(s, t):
        if s.stijl == "foto": img = s.frame_foto(t)
        elif s.stijl == "polaroid": img = s.frame_polaroid(t)
        else: img = s.frame_film(t)
        fl = 0.0
        for g in [BAR] + [s.T_HAAK + i * s.T_ITEM for i in range(len(s.items) + 1)]:
            if g - 0.02 <= t < g + 0.2: fl = max(fl, 1 - seg(t, g, g + 0.2))
        if fl > 0 and s.stijl != "foto": img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int((150 if abs(t - BAR) < 0.3 else 90) * fl))))
        return img.convert("RGB")

    def render(s, uit, deuntje=None, eigen_muziek=False):
        tmp = uit + ".stil.mp4"; s.vorig = None; s.vorig_kandidaat = None
        p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
        kvorig = 0
        for n in range(int(s.duur * FPS)):
            t = n / FPS; k, _ = s.fase(t)
            if k != kvorig:
                s.bronnen[kvorig].stop(); s.vorig = s.vorig_kandidaat; kvorig = k
            p.stdin.write(s.frame(t).tobytes())
        for b in s.bronnen: b.stop()
        p.stdin.close(); p.wait()
        if eigen_muziek:
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", tmp, "-i", deuntje, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                            "-c:a", "aac", "-b:a", "160k", "-t", f"{s.duur:.2f}", "-movflags", "+faststart", uit], check=True)
            os.remove(tmp)
        elif deuntje and os.path.exists(deuntje):
            e = 8 * BAR
            fc = (f"[1:a]atrim=0:{e:.4f},asetpts=PTS-STARTPTS[a0];"
                  f"[1:a]atrim={BAR:.4f}:{e:.4f},asetpts=PTS-STARTPTS[a1];[a1]asplit=2[a2][a3];"
                  f"[a0][a2][a3]concat=n=3:v=0:a=1,afade=t=out:st={s.duur - 1.0:.2f}:d=1.0,volume=-2dB[a]")
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", tmp, "-i", deuntje, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                            "-c:a", "aac", "-b:a", "128k", "-t", f"{s.duur:.2f}", "-movflags", "+faststart", uit], check=True)
            os.remove(tmp)
        else: os.replace(tmp, uit)


def zet_tempo(bpm):
    """Andere maat (bijv. 108 bpm voor het roadtrip-deuntje): alle tijden schuiven mee."""
    import reel as _r
    g = globals()
    _r.BPM = bpm; _r.BEAT = 60 / bpm; _r.BAR = 4 * _r.BEAT
    g["BEAT"], g["BAR"] = _r.BEAT, _r.BAR


def roadtrip(duur, uit, seed=11, prog="am"):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio", "muziek_roadtrip.py")
    subprocess.run([sys.executable, p, f"{duur:.2f}", uit, str(seed), prog], check=True, stdout=subprocess.DEVNULL)
    return uit


if __name__ == "__main__":
    a = sys.argv[1:]; deun = None; merk = "bespaarvriend"
    if "--roadtrip" in a:
        a.remove("--roadtrip"); zet_tempo(108)
        data = json.load(open(a[0])); i = a.index("--merk") if "--merk" in a else -1
        merk = a[i + 1] if i >= 0 else merk
        r = FotoReel(data, merk); wav = a[1] + ".muziek.wav"
        roadtrip(r.duur, wav, data.get("muziek_seed", 11), data.get("muziek_prog", "am"))
        r.render(a[1], wav, eigen_muziek=True); os.remove(wav); print(a[1], f"{r.duur:.1f}s"); sys.exit()
    if "--deuntje" in a: i = a.index("--deuntje"); deun = a[i + 1]; del a[i:i + 2]
    if "--merk" in a: i = a.index("--merk"); merk = a[i + 1]; del a[i:i + 2]
    data = json.load(open(a[0])); r = FotoReel(data, merk); r.render(a[1], deun); print(a[1], f"{r.duur:.1f}s")
