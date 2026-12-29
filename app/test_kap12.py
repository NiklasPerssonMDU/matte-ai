"""Test av kapitel 12-mallarna (primitiva funktioner).

Oberoende kontroll: integranden läses ur uppgiftstexten som studenten ser den, och
facit deriveras numeriskt med mpmath (med d/dx ln|u| = u'/u). Dessutom kontrolleras
att rättningen godkänner facit skrivet som studenten skulle skriva det, att den
underkänner ett felaktigt svar och att + C och ln|…| hanteras.

    python3 test_kap12.py [antal per mall]
"""

import re
import sys

import mpmath as mp
from sympy import Abs, lambdify, sympify

import kap08 as K8
import kap12 as K
from kap12 import x

mp.mp.dps = 40
PUNKTER = ["0.37", "1.3", "2.1", "0.8", "3.7", "-1.6", "-0.45", "5.2", "-3.3"]


def integrand(ut):
    m = re.match(r"^Bestäm ∫ \((.*)\) dx\.$", ut)
    return K8.tolka(m.group(1))


def stammer(F, f):
    """F' = f numeriskt i minst tre punkter där båda är reella."""
    G = lambdify(x, sympify(F).replace(Abs, lambda a: a), "mpmath")
    g = lambdify(x, f, "mpmath")
    ok = 0
    for t in PUNKTER:
        try:
            v = g(mp.mpf(t))
            w = mp.diff(G, mp.mpf(t))
        except Exception:
            continue
        if mp.im(v) != 0 or abs(mp.im(w)) > 1e-25:
            continue
        if abs(v - mp.re(w)) > mp.mpf(10) ** -15 * max(1, abs(v)):
            return False
        ok += 1
    return ok >= 3


def som_student(F):
    """Facit skrivet som en student: ln|…| med streck, ^ för potens, + C."""
    s = K.asc(F)
    s = re.sub(r"Abs\(", "abs(", s)
    return s.replace("*", "") .replace("e^(", "e^(") + " + C"


def kontroll(u):
    fel = []
    allt = u["uppgift_text"] + " " + " ".join(s["text"] for s in u["steg"])
    if re.search(r"\d\.\d", re.sub(r"\(\d+\.\d+\)", "", allt)):
        fel.append("decimaltal i texten")
    if "≈" in allt:
        fel.append("≈ i texten")
    f = integrand(u["uppgift_text"])
    kf = u["facit"]["svar"]
    F = sympify(kf["primitiv"])
    if sympify(kf["integrand"]) != f and not stammer(F, f):
        fel.append("integranden i facit skiljer sig från uppgiftstexten")
    if not stammer(F, f):
        fel.append("facit deriverat ger inte integranden")
    r = K.ratta_primitiv(kf, som_student(F))
    if r["status"] != "ratt":
        fel.append("facit underkänns: " + som_student(F) + " → " + r["meddelande"])
    r = K.ratta_primitiv(kf, K.asc(F) + " + x + C")
    if r["status"] == "ratt":
        fel.append("fel svar godkänns")
    r = K.ratta_primitiv(kf, som_student(F)[:-4])
    if r["status"] != "ratt" or "+ C" not in r["meddelande"]:
        fel.append("saknad konstant ger ingen påminnelse")
    for u_, _ in kf["fel"]:
        if stammer(sympify(u_), f):
            fel.append("ett typiskt fel är egentligen rätt")
    return fel


def tolkfall():
    fall = [
        ({"integrand": "1/x"}, "ln|x| + C", "ratt"),
        ({"integrand": "1/x", "abs": True}, "ln(x) + C", "ej_forenklat"),
        ({"integrand": "2*x"}, "x^2", "ratt"),
        ({"integrand": "2*x"}, "t^2 + C", "fel"),
        ({"integrand": "exp(2*x)"}, "F(x) = e^(2x)/2 + C", "ratt"),
        ({"integrand": "cos(x)"}, "-sin(x) + C", "fel"),
    ]
    fel = []
    for kf, svar, st in fall:
        kf = dict({"primitiv": "0", "fel": [], "abs": False}, **kf)
        kf["integrand"] = str(sympify(kf["integrand"]))
        r = K.ratta_primitiv(kf, svar)
        if r["status"] != st:
            fel.append(svar + " gav " + r["status"])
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
        print(f"{namn:16s} {n:4d} uppgifter, {len(unika):4d} olika, {antal_fel} fel")
        if exempel:
            print("   exempel:", exempel)
    tf = tolkfall()
    print("tolkningsfall:", "ok" if not tf else tf)
    totalt += len(tf)
    print("TOTALT", totalt, "fel")
