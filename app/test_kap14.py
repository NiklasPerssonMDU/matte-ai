"""Test av kapitel 14-mallarna (användning av integraler).

Oberoende kontroll: uppgiften läses ur uppgiftstexten som studenten ser den och facit
räknas om numeriskt med mpmath: area som ∫|f − g| (uppdelat i skärningspunkter som SymPy
löser fram), volym kring x-axeln ∫ π f², kring y-axeln ∫ 2πx f, skivformeln med
tvärsnittsarean och kurvlängd ∫ √(1 + f'²) med numerisk derivata. Rättningen ska
godkänna facit (även med enhet) och underkänna fel.

    python3 test_kap14.py [antal per mall]
"""

import re
import sys

import mpmath as mp
from sympy import lambdify, solve, sympify

import kap08 as K8
import kap14 as K
from kap14 import x

mp.mp.dps = 30


def T(s):
    return K8.tolka(s)


def quad_split(fun, a, b, extra=()):
    pts = sorted({float(a), float(b)} | {float(p) for p in extra if a < p < b})
    return mp.quad(fun, [mp.mpf(p) for p in pts])


def facitvarde(u):
    return sympify(u["facit"]["svar"]["varde"])


def kontroll(u):
    fel = []
    ut = u["uppgift_text"]
    allt = ut + " " + " ".join(s["text"] for s in u["steg"])
    if re.search(r"\d\.\d", allt) or "≈" in allt:
        fel.append("decimaltal eller ≈ i texten")
    v = facitvarde(u)
    m = re.match(r"^Beräkna arean mellan y = (.+) och x-axeln\.$", ut)
    n = None
    if m:
        f = T(m.group(1))
        r = sorted(float(z) for z in solve(f, x))
        g = lambdify(x, f, "mpmath")
        n = mp.quad(g, [mp.mpf(r[0]), mp.mpf(r[-1])])
    m = m or None
    if n is None:
        m = re.match(r"^Beräkna arean mellan y = (.+) och y = (.+?)( för (.+) <= x <= (.+))?\.$", ut)
        if m:
            f, g_ = T(m.group(1)), T(m.group(2))
            r = sorted(float(z) for z in solve(f - g_, x) if z.is_real)
            a, b = (float(T(m.group(4))), float(T(m.group(5)))) if m.group(3) else (r[0], r[-1])
            h = lambdify(x, f - g_, "mpmath")
            n = quad_split(lambda s: abs(h(s)), a, b, r)
    if n is None:
        m = re.match(r"^Området under y = (.+), (.+) <= x <= (.+), roterar kring (x|y)-axeln\. Beräkna volymen\.$", ut)
        if m:
            f = lambdify(x, T(m.group(1)), "mpmath")
            a, b = T(m.group(2)), T(m.group(3))
            if m.group(4) == "x":
                n = mp.quad(lambda s: mp.pi * f(s) ** 2, [a, b])
            else:
                n = mp.quad(lambda s: 2 * mp.pi * s * f(s), [a, b])
    if n is None:
        m = re.match(r"^En kropp ligger mellan x = (.+) och x = (.+)\. Varje tvärsnitt vinkelrätt mot "
                     r"x-axeln är (en kvadrat med sidan|en halvcirkel med diametern|en likbent rätvinklig triangel med "
                     r"kateten) (.+)\. Beräkna volymen\.$", ut)
        if m:
            s_ = lambdify(x, T(m.group(4)), "mpmath")
            form = m.group(3)
            area = {"en kvadrat med sidan": lambda s: s ** 2,
                    "en halvcirkel med diametern": lambda s: mp.pi * (s / 2) ** 2 / 2,
                    "en likbent rätvinklig triangel med kateten": lambda s: s * s / 2}[form]
            n = mp.quad(lambda z: area(s_(z)), [T(m.group(1)), T(m.group(2))])
    if n is None:
        m = re.match(r"^Beräkna längden av kurvan y = (.+) för (.+) <= x <= (.+)\.$", ut)
        if m:
            f = lambdify(x, T(m.group(1)), "mpmath")
            n = mp.quad(lambda s: mp.sqrt(1 + mp.diff(f, s) ** 2), [mp.mpf(T(m.group(2)).evalf(40)),
                                                                     mp.mpf(T(m.group(3)).evalf(40))])
    if n is None:
        return ["kunde inte läsa uppgiften: " + ut]
    if abs(n - mp.mpf(v.evalf(40))) > mp.mpf(10) ** -10 * max(1, abs(n)):
        fel.append(f"facit {v} men numeriskt {n}")
    svar = K.asc(v)
    for s in (svar, svar + " areaenheter" if "arean" in ut else svar + " volymenheter"):
        r = K.ratta(u, {"svar": s})["svar"]
        if r["status"] != "ratt":
            fel.append("facit underkänns: " + s + " → " + r["meddelande"])
    if K.ratta(u, {"svar": svar + " + 1"})["svar"]["status"] == "ratt":
        fel.append("fel svar godkänns")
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
        print(f"{namn:12s} {n:4d} uppgifter, {len(unika):4d} olika, {antal_fel} fel")
        if exempel:
            print("   exempel:", exempel)
    print("TOTALT", totalt, "fel")
