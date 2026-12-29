"""Test av kapitel 13-mallarna (integraler).

Oberoende kontroll: uppgiften läses ur uppgiftstexten som studenten ser den och facit
kontrolleras numeriskt med mpmath (quad, även över oändliga intervall och med
singulära ändpunkter), derivator av integraler med variabel gräns med numerisk
derivering av en numerisk integral, och divergens genom att integralen upp till ett
stort X (eller från ett litet ε) växer. Rättningen ska godkänna facit och underkänna fel.

    python3 test_kap13.py [antal per mall]
"""

import re
import sys

import mpmath as mp
from sympy import Symbol, lambdify, sympify, srepr

import kap08 as K8
import kap13 as K
from kap13 import x

mp.mp.dps = 30
t = Symbol("t")
TOL = mp.mpf(10) ** -12


def tolka(s):
    return K8.tolka(s.replace("oo", "oo"))


def num_int(f, a, b):
    g = lambdify(x, f, "mpmath")
    a = mp.inf if a == "oo" else mp.mpf(tolka(a).evalf(40))
    b = mp.inf if b == "oo" else mp.mpf(tolka(b).evalf(40))
    return mp.quad(g, [a, b])


def divergent(f, a, b):
    """Numerisk divergens: integralen växer när X → ∞ (eller ε → 0⁺ vid a resp. b)."""
    g = lambdify(x, f, "mpmath")
    A = mp.mpf(tolka(a).evalf(40))
    if b == "oo":
        v1, v2 = mp.quad(g, [A, 1e4]), mp.quad(g, [A, 1e8])
    else:
        B = mp.mpf(tolka(b).evalf(40))
        try:
            g(A)
            sing = "b"
        except Exception:
            sing = "a"
        if sing == "a":
            v1, v2 = mp.quad(g, [A + 1e-4, B]), mp.quad(g, [A + 1e-8, B])
        else:
            v1, v2 = mp.quad(g, [A, B - 1e-4]), mp.quad(g, [A, B - 1e-8])
    return abs(v2) > abs(v1) + 1


def kontroll(u):
    fel = []
    ut = u["uppgift_text"]
    allt = ut + " " + " ".join(s["text"] for s in u["steg"])
    if re.search(r"\d\.\d", allt) or "≈" in allt:
        fel.append("decimaltal eller ≈ i texten")
    fk = u["facit"]
    m = re.match(r"^(Beräkna|Undersök|Avgör konvergens för) ∫_\{(.+?)\}\^\{(.+?)\} \((.*)\) dx(.*)$", ut)
    if m:
        a, b, f = m.group(2), m.group(3), tolka(m.group(4))
        if m.group(1) == "Avgör konvergens för":
            kon = not divergent(f, a, b)
            if (fk["svar"]["ratt"] == "konvergent") != kon:
                fel.append("fel slutsats om konvergens")
            if K.ratta_val(fk["svar"], fk["svar"]["ratt"])["status"] != "ratt":
                fel.append("rätt val underkänns")
            return fel
        kf = fk.get("svar") or fk.get("integral")
        if kf["typ"] == "generaliserad" and kf["varde"] == K.DIVERGENT:
            if not divergent(f, a, b):
                fel.append("facit säger divergent men integralen ser konvergent ut")
            if K.ratta_generaliserad(kf, "divergent")["status"] != "ratt":
                fel.append("divergent underkänns")
            if K.ratta_generaliserad(kf, "1/2")["status"] == "ratt":
                fel.append("ett värde godkänns för divergent integral")
        else:
            v = sympify(kf["varde"])
            n = num_int(f, a, b)
            if abs(n - mp.mpf(v.evalf(40))) > TOL * max(1, abs(n)):
                fel.append(f"värdet stämmer inte: facit {v}, numeriskt {n}")
            svar = K.asc(v)
            r = (K.ratta_generaliserad if kf["typ"] == "generaliserad" else K8.ratta_exakt)(kf, svar)
            if r["status"] != "ratt":
                fel.append("facit underkänns: " + svar + " → " + r["meddelande"])
            r = (K.ratta_generaliserad if kf["typ"] == "generaliserad" else K8.ratta_exakt)(kf, svar + " + 1")
            if r["status"] == "ratt":
                fel.append("fel värde godkänns")
            if kf["typ"] == "generaliserad" and K.ratta_generaliserad(kf, "divergent")["status"] == "ratt":
                fel.append("divergent godkänns för konvergent integral")
        if "area" in fk:
            # area: summan av |∫| mellan nollställen, numeriskt med |f|
            g = lambdify(x, f, "mpmath")
            ia, ib = int(tolka(a)), int(tolka(b))
            A = mp.quad(lambda s: abs(g(s)), [mp.mpf(k) for k in range(ia, ib + 1)])
            fa = sympify(fk["area"]["varde"])
            if abs(A - mp.mpf(fa.evalf(40))) > mp.mpf(10) ** -8:
                fel.append("arean stämmer inte")
        return fel
    m = re.match(r"^Derivera ∫_\{(.+?)\}\^\{(.+?)\} \((.*)\) dt\.$", ut)
    if m:
        lo, hi = tolka(m.group(1)), tolka(m.group(2))
        ft = K8.tolka(m.group(3).replace("t", "x")).subs(x, t) if False else sympify(
            m.group(3).replace("^", "**"), locals={"t": t, "e": sympify("E")})
        d = sympify(fk["svar"]["uttryck"])
        F = lambdify(t, ft, "mpmath")
        LO, HI = lambdify(x, lo, "mpmath"), lambdify(x, hi, "mpmath")
        G = lambda s: mp.quad(F, [LO(s), HI(s)])
        D = lambdify(x, d, "mpmath")
        for p in ["0.6", "1.1", "0.3"]:
            n = mp.diff(G, mp.mpf(p))
            if abs(n - D(mp.mpf(p))) > mp.mpf(10) ** -10 * max(1, abs(n)):
                fel.append(f"derivatan stämmer inte i x = {p}")
                break
        return fel
    fel.append("kunde inte läsa uppgiftstexten: " + ut)
    return fel


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    totalt = 0
    for namn in K.MALLAR:
        unika, antal_fel, exempel = set(), 0, None
        for seed in range(n):
            u = K.generera(mall=namn, seed=seed)
            unika.add(u["uppgift_text"])
            f = kontroll(u)
            if f:
                antal_fel += 1
                exempel = exempel or (u["uppgift_text"], f)
        totalt += antal_fel
        print(f"{namn:20s} {n:4d} uppgifter, {len(unika):4d} olika, {antal_fel} fel")
        if exempel:
            print("   exempel:", exempel)
    print("TOTALT", totalt, "fel")
