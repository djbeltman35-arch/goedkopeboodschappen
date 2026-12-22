"""Eigen recepten van Boodschappenvergelijk, met eigen hoeveelheden en bereiding (scripts/maaltijden_eigen.txt)."""
import os, re, unicodedata
EIGEN_BRON = ("Boodschappenvergelijk", None)
# Nieuwe ingrediënten, zelfde opbouw als I in maaltijden.py
I_EIGEN = {
    "kipgehakt": (["kipgehakt", "kip gehakt"], 150, None, ["burger", "balletjes", "schnitzel", "gekruid", "slavink", "vega", "gebraden"]),
    "paneermeel": (["paneermeel"], 360, None, ["panko", "japans"]),
    "bieten": (["gekookte bieten", "bietjes gekookt", "bieten gekookt", "bieten", "rode bieten", "bietjes"], 43, None, ["sap", "salade", "zuur", "zoetzuur", "pot", "chips", "carpaccio", "burger", "spread", "hummus", "zoet"]),
    "falafel": (["falafel"], 260, None, ["wrap", "saus", "mix", "burger", "maaltijd", "pita", "bowl", "salade"]),
    "hoemoes": (["hoemoes naturel", "hummus naturel", "hoemoes", "hummus"], 290, None, ["pesto", "biet", "truffel", "chips", "dip box", "sticks"]),
}
def _slug(t):
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.replace("'", "")).strip("-")
def laad(I):
    uit = []
    for regel in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maaltijden_eigen.txt"), encoding="utf-8"):
        if not regel.strip() or regel.startswith("#"): continue
        soort, tijd, naam, vlag, ings, stappen = [x.strip() for x in regel.rstrip("\n").split("|")]
        ing = []
        for d in ings.split(";"):
            d = d.strip()
            if d.startswith("+"):
                n, q, k = d[1:].rsplit(" ", 2); ing.append(("olie", int(q) / 1000, n, "v", int(k))); continue
            opt = d.startswith("?"); d = d.lstrip("?"); d, _, toon = d.partition("=")
            sleutel, q = d.rsplit(" ", 1)
            if sleutel not in I: raise KeyError(f"{naam}: onbekend ingrediënt {sleutel}")
            ing.append((sleutel, int(q) / 1000, toon or sleutel[0].upper() + sleutel[1:]) + (("o",) if opt else ()))
        uit.append({"slug": _slug(naam), "naam": naam, "soort": soort, "tijd": int(tijd), "bron": EIGEN_BRON, "ing": ing, "eigen": True,
                    "stappen": [s.strip() for s in stappen.split(";") if s.strip()], **({"vegan": True} if vlag == "V" else {})})
    return uit
