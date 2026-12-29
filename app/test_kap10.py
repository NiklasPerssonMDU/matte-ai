"""Test av kapitel 10-mallarna (derivator).

Oberoende kontroll: uppgiften läses som studenten ser den (uppgift_text) och facit
kontrolleras med andra metoder än mallarna: numerisk derivering (mpmath), SymPy:s
idiff för implicit derivering, tät provtagning för största/minsta värde, numeriska
gränsvärden för asymptoter och teckenstudier för stationära punkter.

    python3 test_kap10.py [antal per mall]
"""

import re
import sys

import mpmath as mp
from sympy import Symbol, diff, idiff, lambdify, simplify, solveset, sympify, S, Interval
from sympy.parsing.sympy_parser import parse_expr

import kap08 as K8
import kap10 as K
import rationella as R
from kap10 import x

mp.mp.dps = 40
y = Symbol("y")


def tal(t):
    return K8.tolka(t.replace("−", "-"))


def num_derivata(f, t):
    g = lambdify(x, f, "mpmath")
    return mp.diff(g, mp.mpf(t))


def samma_derivata(f, d):
    """d ska vara derivatan av f: jämför numeriskt i flera punkter."""
    g = lambdify(x, d, "mpmath")
    ok = 0
    for t in ["0.37", "1.3", "2.1", "0.8", "3.7", "-1.6", "-0.45"]:
        try:
            v = g(mp.mpf(t))
            w = num_derivata(f, t)
        except Exception:
            continue
        if mp.im(v) != 0 or mp.im(w) != 0:
            continue
        if abs(v - w) > mp.mpf(10) ** -15 * max(1, abs(w)):
            return False
        ok += 1
    return ok >= 3


def kontroll(namn, u):
    fel = []
    allt = u["uppgift_text"] + " " + " ".join(s["text"] for s in u["steg"])
    if re.search(r"\d\.\d", re.sub(r"(Sats|Exempel|Anm\.) \d+\.\d+|\(\d+\.\d+\)", "", allt)):
        fel.append("decimaltal i texten")
    ut = u["uppgift_text"]
    fk = u["facit"]
    if namn == "definition":
        m = re.match(r"Bestäm f'\((.*?)\) med derivatans definition för f\(x\) = (.*)\.$", ut)
        a, f = tal(m.group(1)), K8.tolka(m.group(2))
        if abs(num_derivata(f, a) - mp.mpf(str(sympify(fk["svar"]["varde"]).evalf(30)))) > 1e-12:
            fel.append("f'(a) stämmer inte")
    elif namn in ("grundregler", "produkt_kvot", "kedja"):
        f = K8.tolka(re.match(r"Derivera f\(x\) = (.*)\.$", ut).group(1))
        d = sympify(fk["svar"]["uttryck"])
        if not samma_derivata(f, d):
            fel.append("derivatan stämmer inte numeriskt")
        if K.ratta(u, {"svar": K.asc(d)})["svar"]["status"] != "ratt":
            fel.append("rätt svar underkänt: " + K.asc(d))
        if K.ratta(u, {"svar": K.asc(d + x)})["svar"]["status"] == "ratt":
            fel.append("fel svar godkänt")
        for e, _ in fk["svar"].get("fel", []):
            if samma_derivata(f, sympify(e)):
                fel.append("ett typiskt fel är egentligen rätt")
    elif namn == "tangent":
        m = re.match(r"Bestäm tangenten och normalen till y = (.*) i punkten där x = (.*)\.$", ut)
        f, a = K8.tolka(m.group(1)), tal(m.group(2))
        k = num_derivata(f, a)
        fa = f.subs(x, a)
        t = sympify(fk["tangent"]["uttryck"])
        n = sympify(fk["normal"]["uttryck"])
        if t.subs(x, a) != fa or n.subs(x, a) != fa:
            fel.append("linjen går inte genom punkten")
        if abs(mp.mpf(str(diff(t, x))) - k) > 1e-12:
            fel.append("tangentens lutning stämmer inte")
        if abs(mp.mpf(str(diff(n, x))) * k + 1) > 1e-12:
            fel.append("normalens lutning stämmer inte")
        for fid, e in (("tangent", t), ("normal", n)):
            if K.ratta(u, {fid: "y = " + K.asc(e)})[fid]["status"] != "ratt":
                fel.append("rätt " + fid + " underkänd")
            if K.ratta(u, {fid: "y = " + K.asc(e + 1)})[fid]["status"] == "ratt":
                fel.append("fel " + fid + " godkänd")
    elif namn == "stationara":
        f = K8.tolka(re.match(r".* till f\(x\) = (.*)\.$", ut).group(1))
        fp = diff(f, x)
        punkter = sorted(solveset(fp, x, S.Reals))
        lmax, lmin, terr = [], [], []
        g = lambdify(x, fp, "mpmath")
        for p in punkter:
            vl, hl = g(mp.mpf(str(p)) - mp.mpf("1e-6")), g(mp.mpf(str(p)) + mp.mpf("1e-6"))
            if vl > 0 > hl:
                lmax.append(p)
            elif vl < 0 < hl:
                lmin.append(p)
            else:
                terr.append(p)
        for fid, lst in (("max", lmax), ("min", lmin), ("terrass", terr)):
            facit = sorted(sympify(v) for v in fk[fid]["varden"])
            if facit != sorted(lst):
                fel.append(fid + " stämmer inte: " + str(facit) + " mot " + str(lst))
            svar = ", ".join(K.asc(v) for v in lst) if lst else "inga"
            if K.ratta(u, {fid: svar})[fid]["status"] != "ratt":
                fel.append("rätt " + fid + " underkänt: " + svar)
    elif namn == "implicit":
        m = re.match(r"Bestäm y' i punkten \((.*?), (.*?)\) på kurvan (.*) = (.*)\.$", ut)
        x0, y0 = S(int(m.group(1))), S(int(m.group(2)))
        F = parse_expr(m.group(3).replace("^", "**").replace("x", "*x").replace("y", "*y")
                       .replace("(*", "(").lstrip("*").replace("+ *", "+ ").replace("- *", "- ")
                       .replace(" *", " "), local_dict={"x": x, "y": y})
        C = S(m.group(4))
        if F.subs({x: x0, y: y0}) != C:
            fel.append("punkten ligger inte på kurvan")
        yp = idiff(F - C, y, x).subs({x: x0, y: y0})
        if simplify(yp - sympify(fk["svar"]["varde"])) != 0:
            fel.append("y' stämmer inte med idiff")
    elif namn == "maxmin":
        m = re.match(r".* av f\(x\) = (.*) då (.*) <= x <= (.*)\.$", ut)
        f, L, U = K8.tolka(m.group(1)), int(m.group(2)), int(m.group(3))
        g = lambdify(x, f, "mpmath")
        vals = [g(L + (U - L) * mp.mpf(i) / 20000) for i in range(20001)]
        for fid, v in (("max", max(vals)), ("min", min(vals))):
            if abs(v - mp.mpf(str(sympify(fk[fid]["varde"]).evalf(30)))) > 1e-6:
                fel.append(fid + " stämmer inte med provtagning")
    elif namn == "asymptoter":
        f = K8.tolka(re.match(r".* till f\(x\) = (.*)\.$", ut).group(1))
        g = lambdify(x, f, "mpmath")
        X = mp.mpf(10) ** 15
        k = g(X) / X
        mm = g(X) - mp.nint(k) * X
        sned = sympify(fk["sned"]["uttryck"])
        if abs(mp.mpf(str(diff(sned, x))) - k) > 1e-9 or abs(mp.mpf(str(sned.subs(x, 0))) - mm) > 1e-9:
            fel.append("sned asymptot stämmer inte")
        d = mp.mpf(str(sympify(fk["lodrat"]["uttryck"])))
        if abs(g(d + mp.mpf("1e-12"))) < 1e9:
            fel.append("lodrät asymptot stämmer inte")
        if K.ratta(u, {"sned": "y = " + K.asc(sned)})["sned"]["status"] != "ratt":
            fel.append("rätt sned asymptot underkänd")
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
        print("%-13s %5d uppgifter, %4d olika, %d fel" % (namn, n, len(unika), len(fel)))
        for s, f in fel[:4]:
            print("    seed", s, ":", f)
    print("TOTALT", totalt, "fel")


if __name__ == "__main__":
    main()
