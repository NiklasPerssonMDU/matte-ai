"""Test av kapitel 9-mallarna (gränsvärden).

Oberoende kontroll: uppgiften läses som studenten ser den (uppgift_text), och
gränsvärdet räknas ut numeriskt med mpmath (60 siffror) genom att sätta in x-värden
mycket nära gränspunkten, eller mycket stora x. Mallarna själva jämför med SymPy:s
limit(), så testet använder en annan metod.

    python3 test_kap09.py [antal per mall]
"""

import re
import sys

import mpmath as mp
from sympy import lambdify, oo, sympify

import kap08 as K8
import kap09 as K
from kap09 import x

mp.mp.dps = 60


def las_punkt(t):
    t = t.replace("−", "-").replace("∞", "oo").replace("π", "pi")
    return K8.tolka(t) if t not in ("oo", "-oo") else (oo if t == "oo" else -oo)


def numeriskt(f, a, sida):
    """f nära a från sidan (+1/−1), eller för stora |x|."""
    g = lambdify(x, f, "mpmath")
    if a == oo:
        xs = [mp.mpf(10) ** 14, mp.mpf(10) ** 16]
    elif a == -oo:
        xs = [-mp.mpf(10) ** 14, -mp.mpf(10) ** 16]
    else:
        a = mp.mpf(str(sympify(a).evalf(70)))
        xs = [a + sida * mp.mpf(10) ** -16, a + sida * mp.mpf(10) ** -20]
    return [g(v) for v in xs]


def stammer(vals, v):
    if v == K.SAKNAS:
        return None
    if v in (oo, -oo):
        s = 1 if v == oo else -1
        return all(mp.re(w) * s > 10 ** 6 for w in vals) and abs(vals[1]) >= abs(vals[0])
    vv = mp.mpf(str(sympify(v).evalf(70)))
    return all(abs(w - vv) < mp.mpf(10) ** -8 * max(1, abs(vv)) for w in vals)


def kontroll(namn, u):
    fel = []
    allt = u["uppgift_text"] + " " + " ".join(s["text"] for s in u["steg"])
    if re.search(r"\d\.\d", re.sub(r"(Sats|Exempel) \d+\.\d+|\(\d+\.\d+\)", "", allt)):
        fel.append("decimaltal i texten")
    ut = u["uppgift_text"]
    if namn == "ensidig":
        m = re.match(r"Bestäm .* lim_\{x→(.*?)\} av f\(x\) = (.*)\.$", ut)
        a, f = las_punkt(m.group(1)), K8.tolka(m.group(2))
        for fid, sida in (("hoger", 1), ("vanster", -1)):
            v = sympify(u["facit"][fid]["varde"])
            if not stammer(numeriskt(f, a, sida), v):
                fel.append(fid + "gränsvärdet stämmer inte")
        hv = sympify(u["facit"]["hoger"]["varde"])
        vv = sympify(u["facit"]["vanster"]["varde"])
        tva = u["facit"]["tva"]["varde"]
        if (tva == K.SAKNAS) != (hv != vv):
            fel.append("det tvåsidiga gränsvärdet stämmer inte")
        kontr = {"hoger": hv, "vanster": vv}
    else:
        m = re.match(r"Beräkna lim_\{x→(.*?)\} (.*)\.$", ut)
        a, f = las_punkt(m.group(1)), K8.tolka(m.group(2))
        v = sympify(u["facit"]["svar"]["varde"])
        sidor = [1] if a in (oo, -oo) else [1, -1]
        for sida in sidor:
            if not stammer(numeriskt(f, a, sida), v):
                fel.append("gränsvärdet stämmer inte numeriskt (sida %d)" % sida)
        kontr = {"svar": v}
    for fid, v in kontr.items():
        r = K.ratta(u, {fid: K.asc(v) if v not in (oo, -oo) else ("oo" if v == oo else "-oo")})
        if r[fid]["status"] != "ratt":
            fel.append("rätt svar underkänt: " + fid + " " + str(v) + " " + str(r[fid]))
        fels = "5/7" if v in (oo, -oo) else K.asc(v + 1)
        if K.ratta(u, {fid: fels})[fid]["status"] == "ratt":
            fel.append("fel svar godkänt: " + fid)
    return fel


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    totalt = 0
    for namn in K.MALLAR:
        fel, unika = [], set()
        for seed in range(n):
            try:
                u = K.generera(mall=namn, seed=seed)
            except Exception as e:
                fel.append((seed, "genereringsfel: " + repr(e)))
                continue
            unika.add(u["uppgift_text"])
            try:
                fel += [(seed, f + " i " + u["uppgift_text"]) for f in kontroll(namn, u)]
            except Exception as e:
                fel.append((seed, "testfel: " + repr(e) + " i " + u["uppgift_text"]))
        totalt += len(fel)
        print("%-12s %5d uppgifter, %4d olika, %d fel" % (namn, n, len(unika), len(fel)))
        for s, f in fel[:4]:
            print("    seed", s, ":", f)
    # Tolkning av gränsvärdessvar
    prov = [("oo", oo), ("∞", oo), ("-∞", -oo), ("−oo", -oo), ("saknas", K.SAKNAS),
            ("e^6", sympify("exp(6)")), ("ln(3)/2", sympify("log(3)/2")),
            ("lim = 3/2", sympify("3/2"))]
    for t, v in prov:
        if K.tolka_grans(t) != v and not (v != K.SAKNAS and K8._lika(K.tolka_grans(t), v)):
            print("tolkningsfel:", t)
            totalt += 1
    print("TOTALT", totalt, "fel")


if __name__ == "__main__":
    main()
