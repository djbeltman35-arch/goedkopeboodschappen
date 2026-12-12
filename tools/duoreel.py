#!/usr/bin/env python3
"""Gezamenlijke film-reel voor Bespaarvriend + Boodschappenvergelijk.nl (12 dec 2026).

Zelfde filmstijl en roadtrip-muziek (108 bpm) als de laatste fotoreels, maar:
  - merkpil bovenin met beide namen
  - per punt een klein label met de site waar het over gaat ("site": "bespaarvriend"|"boodschappen")
  - slot met twee sitepillen onder elkaar
Gebruik: python3 duoreel.py data.json uit.mp4
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fotoreel
fotoreel.zet_tempo(108)
from fotoreel import FotoReel, roadtrip
import reel as R
from reel import W, KOP, KOP6, TXT, TXT4, font, seg, ease_back, ease_out, pop_laag, tekstlaag, kick, MERKEN

LABELS = {"bespaarvriend": "BESPAARVRIEND.NL", "boodschappen": "BOODSCHAPPENVERGELIJK.NL"}


class DuoReel(FotoReel):
    def merkpil(s, img, a=1.0):
        t = "BESPAARVRIEND  +  BOODSCHAPPENVERGELIJK.NL"; d0 = ImageDraw.Draw(img); maat = 44
        while d0.textlength(t, font=font(KOP6, maat)) > 900: maat -= 2
        f = font(KOP6, maat); L = d0.textlength(t, font=f) + 70
        pil = Image.new("RGBA", (int(L) + 4, 84), (0, 0, 0, 0)); pd = ImageDraw.Draw(pil)
        pd.rounded_rectangle([0, 0, L, 80], 40, fill=s.m["bg2"] + (215,)); pd.text((L / 2, 41), t, font=f, fill=(255, 255, 255), anchor="mm")
        pop_laag(img, pil, W / 2, 130, 1, alpha=a)

    def frame_film(s, t):
        img = super().frame_film(t)
        k, u = s.fase(t)
        if 1 <= k <= len(s.items):           # sitelabel boven het punt
            it = s.items[k - 1]; lab = LABELS.get(it.get("site"))
            if lab:
                d = ImageDraw.Draw(img); f = font(KOP6, 40); L = d.textlength(lab, font=f) + 56
                pil = Image.new("RGBA", (int(L) + 4, 74), (0, 0, 0, 0)); pd = ImageDraw.Draw(pil)
                pd.rounded_rectangle([0, 0, L, 70], 35, fill=(255, 255, 255, 235)); pd.text((L / 2, 36), lab, font=f, fill=s.m["bg2"], anchor="mm")
                pop_laag(img, pil, W / 2, 330, ease_back(seg(u, 0.1, 0.4), 2.0))
        return img

    def sitepil(s, img, d, t, y):
        for n, site in enumerate(["bespaarvriend.nl", "boodschappenvergelijk.nl"]):
            b = ease_back(seg(t, (1.5 + n) * R.BEAT, (1.5 + n) * R.BEAT + 0.4))
            if b <= 0: continue
            fs = font(KOP, 84)
            while d.textlength(site, font=fs) > 860: fs = font(KOP, fs.size - 4)
            L = d.textlength(site, font=fs) + 100
            pil = Image.new("RGBA", (int(L) + 20, 160), (0, 0, 0, 0)); pd = ImageDraw.Draw(pil)
            pd.rounded_rectangle([0, 0, L, 146], 73, fill=s.m["geel"]); pd.text((L / 2, 73), site, font=fs, fill=s.m["ink"], anchor="mm")
            pop_laag(img, pil, W / 2, y + n * 180, b * (1 + 0.04 * kick(t + 1)))
        c = ease_out(seg(t, 3.5 * R.BEAT, 3.5 * R.BEAT + 0.3))
        if c > 0:
            pop_laag(img, tekstlaag(s.sl.get("onder", "Gratis voor iedereen"), font(TXT, 56), (255, 255, 255), schaduw=True), W / 2, y + 340, 1, alpha=c)
            pop_laag(img, tekstlaag("link in bio", font(TXT4, 48), (255, 255, 255), schaduw=True), W / 2, y + 420, 1, alpha=c * 0.9)


if __name__ == "__main__":
    data = json.load(open(sys.argv[1])); uit = sys.argv[2]
    r = DuoReel(data, "bespaarvriend")
    if "--frames" in sys.argv:              # alleen losse stilstaande beelden om te controleren
        for t in [float(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(",")]:
            k, u = r.fase(t)
            for b in r.bronnen: b.stop()
            src = r.bronnen[k]; src.start()
            for _ in range(int(u * R.FPS)): src.frame(0)   # vooruitspoelen
            r.frame(t).save(f"{uit}-{t:.1f}.jpg", quality=88)
        sys.exit()
    wav = uit + ".muziek.wav"
    roadtrip(r.duur, wav, data.get("muziek_seed", 11), data.get("muziek_prog", "am"))
    tmp = uit[:-4] + ".tmp.mp4"
    r.render(tmp, wav, eigen_muziek=True); os.remove(wav); os.replace(tmp, uit)
    print(uit, f"{r.duur:.1f}s")
