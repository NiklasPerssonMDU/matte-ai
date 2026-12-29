"""Uppgiftsmallar: kapitel 13, Integraler.

Bygger på kursbokens kapitel 13 (sammanfattat i metoder/kap13_integraler.md):
insättningsformeln [F(x)]ₐᵇ, integral som area med tecken, analysens huvudsats med
variabel gräns, variabelbyte med byte av gränser, partialintegration med gränser,
generaliserade integraler som gränsvärden (X → ∞, ε → 0⁺), jämförelse med 1/x^α och
partialbråk/arctan i bestämda integraler. Varje mall skriver lösningen med bokens metod
och kontrollerar värdet med SymPy.

l'Hôpitals regel och pq-formeln används inte.

Körs både lokalt (python3 kap13.py) och i webbläsaren via Pyodide.
"""

import json
import random
import re

from sympy import (Abs, E, Rational, S, Symbol, atan, cos, diff, exp, expand, integrate, log,
                   oo, pi, simplify, sin, sqrt, srepr, sympify)

import kap07 as K7
import kap08 as K8
import kap10 as K10
import kap12 as K12
import rationella as R
from rationella import MINUS, KontrollFel, poly, steg, tal, x

t = Symbol("t")
X = Symbol("X")

KAPITEL = {
    "id": "kap13",
    "namn": "Kapitel 13 – Integraler",
    "prompt": "kap13_integraler.md",
    "nivaer": {
        "1": "1 – insättningsformeln, integral och area",
        "2": "2 – huvudsatsen, variabelbyte och partialintegration med gränser, ∫ till ∞",
        "3": "3 – obegränsad integrand, jämförelse, partialbråk och arctan",
    },
}

DIVERGENT = "divergent"


# ---------------------------------------------------------------- formatering

def skriv(e):
    return K12.skriv(e)


def asc(e):
    return K12.asc(e)


def vtext(v):
    """Ett exakt värde som text: 15/8, e − 1, π/4, ln 3/2."""
    v = S(v)
    if v.is_Rational:
        return tal(v)
    return skriv(v)


def gr(v):
    """En integrationsgräns som text."""
    if v == oo:
        return "∞"
    return vtext(v)


def visa_int(a, b, f, var="x"):
    ftxt = skriv(f).replace("x", var) if var != "x" else skriv(f)
    return [{"typ": "int", "under": gr(a), "over": gr(b)},
            {"typ": "text", "text": ("(" + ftxt + ")" if S(f).is_Add else ftxt) + " d" + var}]


def int_text(a, b, f):
    st = skriv(f)
    return "∫_{" + gr(a) + "}^{" + gr(b) + "} " + ("(" + st + ")" if S(f).is_Add else st) + " dx"


def uppgiftstext(verb, a, b, f):
    return verb + " ∫_{" + asc(a).replace("oo", "oo") + "}^{" + asc(b) + "} (" + asc(f) + ") dx."


def ins_text(F, a, b):
    """[F(x)]ₐᵇ = F(b) − F(a) med värden."""
    Fb, Fa = simplify(F.subs(x, b)), simplify(F.subs(x, a))
    return "[" + skriv(F) + "]_{" + gr(a) + "}^{" + gr(b) + "} = " + paren(Fb) + " " + MINUS + " " \
           + paren(Fa)


def paren(v):
    st = vtext(v)
    return "(" + st + ")" if (st.startswith(MINUS) or S(v).is_Add) else st


# ------------------------------------------------------------------- fälttyper

TIPS_VARDE = "Svara exakt, t.ex. 15/8, e - 1, pi/4 eller ln(3)/2."
TIPS_GEN = ("Skriv värdet exakt om integralen är konvergent, t.ex. 1/2 eller pi/2, och skriv "
            "divergent om den är divergent.")


def falt_varde(fid, etikett, v, fel=()):
    return K8.falt_tal(fid, etikett, v, platshallare="t.ex. 15/8", tips=TIPS_VARDE, fel=fel)


def falt_gen(fid, etikett, v, fel=()):
    return ({"id": fid, "etikett": etikett, "typ": "text",
             "platshallare": "t.ex. 1/2 eller divergent", "tips": TIPS_GEN},
            {"typ": "generaliserad", "varde": DIVERGENT if v == DIVERGENT else srepr(S(v)),
             "fel": [[srepr(S(u)), m] for u, m in fel]})


def falt_val(fid, etikett, alternativ, ratt, medd):
    return ({"id": fid, "etikett": etikett, "typ": "val", "alternativ": alternativ},
            {"typ": "val", "ratt": ratt, "medd": medd})


def uppgift(mall, niva, instruktion, visning, uppgift_text, falt, stegs):
    return K7.uppgift(mall, niva, instruktion, visning, uppgift_text, falt, stegs)


def kontrollera(a, b, f, v):
    facit = integrate(f, (x, a, b))
    if v == DIVERGENT:
        if facit.is_finite:
            raise KontrollFel("integralen är konvergent")
        return
    if simplify(facit - v) != 0 and abs(complex(facit.evalf(30)) - complex(S(v).evalf(30))) > 1e-20:
        raise KontrollFel("värdet stämmer inte")


def nz(rng, lo, hi):
    return R.slumpa_nollskilt(rng, lo, hi)


# ---------------------------------------------------------------- nivå 1

def mall_insattning(rng):
    """Nivå 1: ∫ₐᵇ f dx = [F]ₐᵇ (Sats 13.7)."""
    typ = rng.choice(["poly", "poly", "trig", "inv", "exp"])
    if typ == "poly":
        a = rng.randint(-2, 1)
        b = a + rng.randint(1, 3)
        f = sum(nz(rng, -3, 3) * (n + 1) * x ** n for n in rng.sample([0, 1, 2, 3], 2))
        F = integrate(f, x)
    elif typ == "trig":
        c = nz(rng, -4, 4)
        a, b = rng.choice([(0, pi / 2), (0, pi), (0, pi / 3), (pi / 6, pi / 2), (0, pi / 4)])
        if rng.random() < 0.5:
            f, F = c * sin(x), -c * cos(x)
        else:
            f, F = c * cos(x), c * sin(x)
    elif typ == "inv":
        c = nz(rng, -5, 5)
        a, b = rng.choice([(1, E), (1, E ** 2), (1, 2), (2, 6), (1, 3)])
        f, F = c / x, c * log(x)
    else:
        k = rng.choice([1, 2, 3, -1])
        c = k * nz(rng, -3, 3)
        a, b = 0, rng.choice([1, 2])
        f, F = c * exp(k * x), c * exp(k * x) / k
    v = simplify(F.subs(x, b) - F.subs(x, a))
    if v == 0:
        raise KontrollFel("noll")
    kontrollera(a, b, f, v)
    fel = [(-v, "Du har räknat F(a) − F(b). Insättningsformeln är F(b) − F(a)."),
           (simplify(F.subs(x, b)), "Glöm inte att dra ifrån F(" + gr(a) + ").")]
    fel = [(u, m) for u, m in fel if simplify(u - v) != 0]
    stegs = [
        steg("Ledtråd", "Ta fram en primitiv funktion F och använd insättningsformeln "
                        "[F(x)]ₐᵇ = F(b) − F(a)."),
        steg("Primitiv funktion", "F(x) = " + skriv(F) + "."),
        steg("Sätt in gränserna", int_text(a, b, f) + " = " + ins_text(F, a, b) + "."),
        steg("Svar", vtext(v)),
    ]
    return uppgift("Insättningsformeln", 1, "Beräkna integralen.", visa_int(a, b, f),
                   uppgiftstext("Beräkna", a, b, f), [falt_varde("svar", "Integralens värde", v, fel)],
                   stegs)


def mall_area_tecken(rng):
    """Nivå 1: integral (area med tecken) och arean mellan kurvan och x-axeln."""
    r1, r2 = sorted(rng.sample(range(-3, 4), 2))
    k = rng.choice([1, -1])
    f = expand(k * (x - r1) * (x - r2))
    # intervall som innehåller ett nollställe i det inre
    if rng.random() < 0.5:
        a, b = r1, r2 + rng.randint(1, 2)
        delar = [(r1, r2), (r2, b)]
    else:
        a, b = r1 - rng.randint(1, 2), r2
        delar = [(a, r1), (r1, r2)]
    F = integrate(f, x)
    I = F.subs(x, b) - F.subs(x, a)
    dv = [F.subs(x, q) - F.subs(x, p) for p, q in delar]
    A = sum(abs(d) for d in dv)
    if I == 0 or A == abs(I):
        raise KontrollFel("tråkig")
    kontrollera(a, b, f, I)
    stegs = [
        steg("Ledtråd", "Integralen räknar delar under x-axeln negativt. För arean: ta fram "
                        "nollställena, dela upp och lägg ihop beloppen."),
        steg("Integralen", int_text(a, b, f) + " = " + ins_text(F, a, b) + " = " + vtext(I) + "."),
        steg("Nollställen", poly(f) + " = 0 för x = " + tal(r1) + " och x = " + tal(r2)
             + ". I [" + tal(a) + ", " + tal(b) + "] byter kurvan tecken i x = "
             + tal(r2 if delar[0][1] == r2 and delar[0][0] == r1 and a == r1 else r1) + "."),
        steg("Dela upp", "  ".join(int_text(p, q, f) + " = " + vtext(d) + ";" for (p, q), d in zip(delar, dv))),
        steg("Arean", "A = " + " + ".join(vtext(abs(d)) for d in dv) + " = " + vtext(A) + "."),
        steg("Svar", "Integralen = " + vtext(I) + ", arean = " + vtext(A)),
    ]
    vis = [{"typ": "text", "text": "y = " + poly(f) + ",  " + tal(a) + " ≤ x ≤ " + tal(b)}]
    return uppgift("Integral och area", 1,
                   "Beräkna integralen och arean av området mellan kurvan och x-axeln.", vis,
                   "Beräkna ∫_{" + str(a) + "}^{" + str(b) + "} (" + asc(f) + ") dx och arean mellan "
                   "kurvan och x-axeln.",
                   [falt_varde("integral", "Integralen", I),
                    falt_varde("area", "Arean", A, fel=[(abs(I), "Det där är beloppet av integralen. "
                                                                 "Dela upp vid nollstället.")])],
                   stegs)


# ---------------------------------------------------------------- nivå 2

def mall_huvudsats(rng):
    """Nivå 2: d/dx ∫ₐ^g(x) f(t) dt = f(g(x))·g'(x), ev. variabel undre gräns."""
    ft = rng.choice([exp(-t ** 2), cos(t ** 2), sin(t ** 2), sqrt(1 + t ** 4), 1 / (1 + t ** 3),
                     log(1 + t ** 2), exp(t ** 3)])
    g = rng.choice([x ** 2, x ** 3, 2 * x, sqrt(x), sin(x), 3 * x + 1])
    a = rng.choice([0, 1, 2])
    undre = rng.random() < 0.3
    gp = diff(g, x)
    d = ft.subs(t, g) * gp * (-1 if undre else 1)
    lo, hi = (g, a) if undre else (a, g)
    ftxt = skriv(ft.subs(t, x)).replace("x", "t")
    stegs = [
        steg("Ledtråd", "Integranden har ingen elementär primitiv: använd analysens huvudsats "
                        "och kedjeregeln."),
    ]
    if undre:
        stegs.append(steg("Byt plats på gränserna", "∫_{" + skriv(g) + "}^{" + str(a) + "} " + ftxt
                          + " dt = " + MINUS + "∫_{" + str(a) + "}^{" + skriv(g) + "} " + ftxt + " dt."))
    stegs += [
        steg("Huvudsatsen", "d/dx ∫_{" + str(a) + "}^{g(x)} f(t) dt = f(g(x))·g'(x), med g(x) = "
             + skriv(g) + " och g'(x) = " + skriv(gp) + "."),
        steg("Derivera", (MINUS if undre else "") + skriv(ft.subs(t, g)) + " · " + K10.par_s(gp)
             + " = " + skriv(d) + "."),
        steg("Svar", skriv(d)),
    ]
    fel = [(ft.subs(t, g) * (-1 if undre else 1), "Glöm inte den inre derivatan g'(x) = " + skriv(gp) + "."),
           (-d, "Kontrollera tecknet." + (" Den variabla gränsen är den undre." if undre else ""))]
    if gp == 1 or gp == -1:
        fel = fel[1:]
    vis = [{"typ": "text", "text": "d/dx"}, {"typ": "int", "under": gr(lo) if not undre else skriv(g),
                                             "over": skriv(g) if not undre else str(a)},
           {"typ": "text", "text": ftxt + " dt"}]
    return uppgift("Analysens huvudsats", 2, "Derivera med avseende på x.", vis,
                   "Derivera ∫_{" + asc(lo).replace("x", "x") + "}^{" + asc(hi) + "} (" + asc(ft) + ") dt.",
                   [K10.falt_derivata("svar", "Derivatan", d, fel=fel)], stegs)


def mall_variabelbyte_grans(rng):
    """Nivå 2: variabelbyte med nya gränser (Sats 13.8); man går inte tillbaka till x."""
    typ = rng.choice(["pot", "pot", "exp", "lnpot", "kvot"])
    if typ == "pot":
        c0 = rng.randint(1, 3)
        n = rng.randint(2, 4)
        a, b = 0, rng.choice([1, 1, 2])
        g = x ** 2 + c0
        f = x * g ** n
        ft = t ** n / 2
        hak = "t = " + poly(g) + ", dt = 2x dx"
    elif typ == "exp":
        k = rng.choice([1, 2, -1])
        a, b = 0, rng.choice([1, 2])
        g = k * x ** 2
        f = 2 * k * x * exp(g)
        ft = exp(t)
        hak = "t = " + poly(g) + ", dt = " + poly(2 * k * x) + " dx"
    elif typ == "lnpot":
        n = rng.randint(1, 3)
        a, b = 1, rng.choice([E, E ** 2])
        g = log(x)
        f = log(x) ** n / x
        ft = t ** n
        hak = "t = ln x, dt = (1/x) dx"
    else:
        c0 = rng.randint(1, 4)
        a, b = 0, rng.choice([1, 2])
        g = x ** 2 + c0
        f = 2 * x / g
        ft = 1 / t
        hak = "t = " + poly(g) + ", dt = 2x dx"
    ta, tb = simplify(g.subs(x, a)), simplify(g.subs(x, b))
    Ft = integrate(ft, t)
    v = simplify(Ft.subs(t, tb) - Ft.subs(t, ta))
    kontrollera(a, b, f, v)
    wrong = simplify(Ft.subs(t, b) - Ft.subs(t, a))
    fel = [(wrong, "Du har behållit x-gränserna. Vid variabelbyte ska gränserna bytas: x = "
            + gr(a) + " ⇒ t = " + gr(ta) + ", x = " + gr(b) + " ⇒ t = " + gr(tb) + ".")]
    fel = [(u, m) for u, m in fel if simplify(u - v) != 0]
    stegs = [
        steg("Ledtråd", "Finns den inre derivatan som faktor? Byt variabel och byt gränser."),
        steg("Variabelbyte", "[ " + hak + "; x = " + gr(a) + " ⇒ t = " + gr(ta) + ", x = " + gr(b)
             + " ⇒ t = " + gr(tb) + " ]."),
        steg("Integralen i t", "∫_{" + gr(ta) + "}^{" + gr(tb) + "} " + skriv(ft.subs(t, x)).replace("x", "t")
             + " dt = [" + skriv(Ft.subs(t, x)).replace("x", "t") + "]_{" + gr(ta) + "}^{" + gr(tb) + "}."),
        steg("Sätt in", "= " + vtext(v) + ". Man går inte tillbaka till x."),
        steg("Svar", vtext(v)),
    ]
    return uppgift("Variabelbyte med gränser", 2, "Beräkna integralen.", visa_int(a, b, f),
                   uppgiftstext("Beräkna", a, b, f), [falt_varde("svar", "Integralens värde", v, fel)],
                   stegs)


def mall_partial_grans(rng):
    """Nivå 2: ∫ₐᵇ f g dx = [F g]ₐᵇ − ∫ₐᵇ F g' dx."""
    typ = rng.choice(["exp", "sin", "cos", "ln"])
    if typ == "exp":
        k = rng.choice([1, 2])
        h, Fh = exp(k * x), exp(k * x) / k
        g, a, b = x, 0, rng.choice([1, 2])
    elif typ == "sin":
        h, Fh = sin(x), -cos(x)
        g, a, b = x, 0, rng.choice([pi, pi / 2])
    elif typ == "cos":
        h, Fh = cos(x), sin(x)
        g, a, b = x, 0, rng.choice([pi, pi / 2])
    else:
        n = rng.choice([0, 1, 2])
        h, Fh = x ** n, x ** (n + 1) / (n + 1)
        g, a, b = log(x), 1, rng.choice([E, E ** 2])
    c = nz(rng, -3, 3)
    f = c * h * g
    gp = diff(g, x)
    rest = integrate(Fh * gp, x)
    del1 = simplify((Fh * g).subs(x, b) - (Fh * g).subs(x, a))
    del2 = simplify(rest.subs(x, b) - rest.subs(x, a))
    v = simplify(c * (del1 - del2))
    kontrollera(a, b, f, v)
    fel = [(simplify(c * (del1 + del2)), "Teckenfel: formeln är [F·g] − ∫ F·g' dx.")]
    fel = [(u, m) for u, m in fel if simplify(u - v) != 0]
    gtxt = skriv(g)
    stegs = [
        steg("Ledtråd", "Partialintegration: låt " + gtxt + " vara g (deriveras) och "
             + (skriv(h) if h != 1 else "1") + " vara f (integreras)."),
        steg("Välj f och g", "f = " + skriv(h) + ", F = " + skriv(Fh) + ";  g = " + gtxt + ", g' = "
             + skriv(gp) + "."),
        steg("Formeln", "[F·g]_{" + gr(a) + "}^{" + gr(b) + "} = " + vtext(del1) + ",  ∫_{" + gr(a) + "}^{"
             + gr(b) + "} " + skriv(simplify(Fh * gp)) + " dx = [" + skriv(rest) + "]_{" + gr(a) + "}^{"
             + gr(b) + "} = " + vtext(del2) + "."),
        steg("Sätt ihop", (tal(c) + " · " if c != 1 else "") + "(" + vtext(del1) + " " + MINUS + " "
             + paren(del2) + ") = " + vtext(v) + "."),
        steg("Svar", vtext(v)),
    ]
    return uppgift("Partialintegration med gränser", 2, "Beräkna integralen.", visa_int(a, b, f),
                   uppgiftstext("Beräkna", a, b, f), [falt_varde("svar", "Integralens värde", v, fel)],
                   stegs)


def _gen_steg(a, f, F, v, kommentar):
    Fa = simplify(F.subs(x, a))
    FX = simplify(F.subs(x, X))
    gtxt = "lim_{X→∞} (" + skriv(FX).replace("x", "X") + " " + MINUS + " " + paren(Fa) + ")"
    return [
        steg("Ledtråd", "Integralen är generaliserad i ∞. Räkna ∫ₐ^X med insättningsformeln och låt "
                        "sedan X → ∞."),
        steg("Primitiv funktion", "F(x) = " + skriv(F) + "."),
        steg("Upp till X", "∫_{" + gr(a) + "}^{X} " + skriv(f) + " dx = [" + skriv(F) + "]_{" + gr(a)
             + "}^{X} = " + skriv(FX).replace("x", "X") + " " + MINUS + " " + paren(Fa) + "."),
        steg("Gränsvärde", gtxt + (": " + kommentar if kommentar else "") + "."),
        steg("Svar", ("konvergent, värdet " + vtext(v)) if v != DIVERGENT else "divergent"),
    ]


def mall_generaliserad_oo(rng):
    """Nivå 2: ∫ₐ^∞ f dx = lim_{X→∞} ∫ₐ^X f dx (Def. 13.5)."""
    typ = rng.choice(["pot", "pot", "exp", "atan", "inv", "rot"])
    if typ == "pot":
        n = rng.choice([2, 3, 4])
        c = nz(rng, 1, 4) * (n - 1)
        a = rng.choice([1, 1, 2])
        f = c / x ** n
        F = -c / ((n - 1) * x ** (n - 1))
        v = simplify(-F.subs(x, a))
        kom = "termen med X går mot 0"
    elif typ == "exp":
        k = rng.choice([1, 2, 3])
        c = k * nz(rng, 1, 3)
        a = rng.choice([0, 0, 1])
        f = c * exp(-k * x)
        F = -c * exp(-k * x) / k
        v = simplify(-F.subs(x, a))
        kom = "e^(−" + ("" if k == 1 else str(k)) + "X) → 0"
    elif typ == "atan":
        q = rng.choice([1, 1, 2, 3])
        c = q * nz(rng, 1, 3)
        a = rng.choice([0, 0, q])
        f = c / (x ** 2 + q ** 2)
        F = Rational(c, q) * atan(x / q)
        v = simplify(Rational(c, q) * pi / 2 - F.subs(x, a))
        kom = "arctan → π/2"
    elif typ == "inv":
        c = nz(rng, 1, 4)
        a = rng.choice([1, 2])
        f = c / x
        F = c * log(x)
        v = DIVERGENT
        kom = "ln X → ∞, så gränsvärdet saknas"
    else:
        c = nz(rng, 1, 3)
        a = rng.choice([1, 4])
        f = c / sqrt(x)
        F = 2 * c * sqrt(x)
        v = DIVERGENT
        kom = "√X → ∞, så gränsvärdet saknas"
    kontrollera(a, oo, f, v)
    stegs = _gen_steg(a, f, F, v, kom)
    fel = [] if v == DIVERGENT else [(-v, "Kontrollera tecknet: F(X) − F(a).")]
    return uppgift("Generaliserad integral till ∞", 2,
                   "Avgör om integralen är konvergent och beräkna i så fall dess värde.",
                   visa_int(a, oo, f), uppgiftstext("Undersök", a, oo, f),
                   [falt_gen("svar", "Värde (eller divergent)", v, fel)], stegs)


# ---------------------------------------------------------------- nivå 3

def mall_generaliserad_punkt(rng):
    """Nivå 3: obegränsad integrand i en ändpunkt, lim_{ε→0⁺} (Def. 13.6)."""
    typ = rng.choice(["rot", "rot", "pot", "ln", "rot_b"])
    if typ == "rot":
        c = nz(rng, 1, 3)
        a, b = 0, rng.choice([1, 4, 9])
        f = c / sqrt(x)
        F = 2 * c * sqrt(x)
        v = simplify(F.subs(x, b))
        lim = str(2 * c) + "√ε → 0"
    elif typ == "pot":
        n = rng.choice([2, 3])
        c = nz(rng, 1, 3)
        a, b = 0, rng.choice([1, 2])
        f = c / x ** n
        F = -c / ((n - 1) * x ** (n - 1))
        v = DIVERGENT
        lim = "termen med ε går mot ∞, så gränsvärdet saknas"
    elif typ == "ln":
        c = nz(rng, 1, 3)
        a, b = 0, 1
        f = c * log(x)
        F = c * (x * log(x) - x)
        v = -c
        lim = "ε ln ε → 0 (standardgränsvärde) och ε → 0"
    else:
        bb = rng.choice([1, 2, 4])
        c = nz(rng, 1, 3)
        a, b = 0, bb
        f = c / sqrt(bb - x)
        F = -2 * c * sqrt(bb - x)
        v = simplify(2 * c * sqrt(bb))
        lim = "√ε → 0"
    kontrollera(a, b, f, v)
    farlig = b if typ == "rot_b" else a
    if typ == "rot_b":
        upp = "∫_{" + gr(a) + "}^{" + gr(b) + " − ε} " + skriv(f) + " dx = [" + skriv(F) + "]_{" + gr(a) \
              + "}^{" + gr(b) + " − ε}"
    else:
        upp = "∫_{ε}^{" + gr(b) + "} " + skriv(f) + " dx = [" + skriv(F) + "]_{ε}^{" + gr(b) + "}"
    stegs = [
        steg("Ledtråd", "Integranden är obegränsad nära x = " + gr(farlig)
             + ". Skriv integralen som ett gränsvärde med ε → 0⁺."),
        steg("Primitiv funktion", "F(x) = " + skriv(F) + "."),
        steg("Med ε", upp + "."),
        steg("Gränsvärde", "Låt ε → 0⁺: " + lim + "."),
        steg("Svar", ("konvergent, värdet " + vtext(v)) if v != DIVERGENT else "divergent"),
    ]
    return uppgift("Obegränsad integrand", 3,
                   "Avgör om integralen är konvergent och beräkna i så fall dess värde.",
                   visa_int(a, b, f), uppgiftstext("Undersök", a, b, f),
                   [falt_gen("svar", "Värde (eller divergent)", v)], stegs)


def mall_jamforelse(rng):
    """Nivå 3: avgör konvergens med jämförelse mot 1/x^α (Sats 13.10–13.11)."""
    typ = rng.choice(["kon_sin", "kon_poly", "div_poly", "kon_exp", "div_rot"])
    if typ == "kon_sin":
        c = rng.randint(2, 4)
        n = rng.choice([2, 3])
        f = (c + sin(x)) / x ** n
        olik = "0 ≤ " + skriv(f) + " ≤ " + str(c + 1) + "/x" + ("²" if n == 2 else "³") + " eftersom sin x ≤ 1"
        jmf, alfa, svar = str(c + 1) + "/x" + ("²" if n == 2 else "³"), n, "konvergent"
    elif typ == "kon_poly":
        n = rng.choice([2, 3])
        c = rng.randint(1, 5)
        f = 1 / (x ** n + c * x)
        olik = "0 ≤ " + skriv(f) + " ≤ 1/x" + ("²" if n == 2 else "³") + " eftersom nämnaren är större än x" \
               + ("²" if n == 2 else "³")
        jmf, alfa, svar = "1/x" + ("²" if n == 2 else "³"), n, "konvergent"
    elif typ == "div_poly":
        c = rng.randint(1, 5)
        f = x / (x ** 2 + c)
        olik = skriv(f) + " ≥ x/(x² + " + str(c) + "x²) = 1/(" + str(c + 1) + "x) ≥ 0 för x ≥ 1"
        jmf, alfa, svar = "1/(" + str(c + 1) + "x)", 1, "divergent"
    elif typ == "kon_exp":
        n = rng.choice([2, 3])
        f = exp(-x) / x ** n
        olik = "0 ≤ " + skriv(f) + " ≤ 1/x" + ("²" if n == 2 else "³") + " eftersom e^(−x) ≤ 1 för x ≥ 1"
        jmf, alfa, svar = "1/x" + ("²" if n == 2 else "³"), n, "konvergent"
    else:
        c = rng.randint(1, 4)
        f = 1 / sqrt(x + c)
        olik = skriv(f) + " ≥ 1/√(x + " + str(c) + "x) = 1/(√" + str(c + 1) + " · √x) ≥ 0 för x ≥ 1"
        jmf, alfa, svar = "1/√x", Rational(1, 2), "divergent"
    # Slutsatsen följer av olikheten och Sats 13.11; SymPy-kontrollen är en extra säkring
    # (för vissa integrander klarar SymPy inte integralen, då hoppas den över).
    try:
        stat = integrate(f, (x, 1, oo))
        if not stat.has(Symbol("_")) and stat.is_finite is not None and \
                (svar == "konvergent") != bool(stat.is_finite):
            raise KontrollFel("fel slutsats")
    except KontrollFel:
        raise
    except Exception:
        pass
    if svar == "konvergent":
        slut = ("∫₁^∞ " + jmf + " dx är konvergent (α = " + vtext(alfa) + " > 1), så enligt "
                "jämförelsesatsen är även den givna integralen konvergent.")
        ledt = "Hitta en större funktion vars integral är konvergent."
    else:
        slut = ("∫₁^∞ " + jmf + " dx är divergent (α = " + vtext(alfa) + " ≤ 1), så enligt "
                "jämförelsesatsen är även den givna integralen divergent.")
        ledt = "Hitta en mindre, positiv funktion vars integral är divergent."
    stegs = [
        steg("Ledtråd", "Integranden är positiv. Jämför med 1/x^α för stora x. " + ledt),
        steg("Olikhet", olik + "."),
        steg("Standardintegral", "∫₁^∞ 1/x^α dx är konvergent om och endast om α > 1."),
        steg("Slutsats", slut),
        steg("Svar", svar),
    ]
    medd = ("Inte rätt. Jämför med 1/x^α: vilken potens dominerar för stora x?")
    return uppgift("Jämförelse", 3, "Avgör om integralen är konvergent eller divergent.",
                   visa_int(1, oo, f), uppgiftstext("Avgör konvergens för", 1, oo, f),
                   [falt_val("svar", "Integralen är", ["konvergent", "divergent"], svar, medd)], stegs)


def mall_partialbrak_grans(rng):
    """Nivå 3: partialbråk (ln) eller kvadratkomplettering (arctan) i bestämd integral."""
    if rng.random() < 0.55:
        p, q = sorted(rng.sample(range(-3, 4), 2))
        d = q - p
        N = expand((x - p) * (x - q))
        f = d / N
        a = q + rng.randint(1, 2)
        b = a + rng.randint(1, 3)
        F = log(Abs(x - q)) - log(Abs(x - p))
        v = simplify(log(Rational((b - q) * (a - p), (b - p) * (a - q))))
        stegs = [
            steg("Ledtråd", "Faktorisera nämnaren (kvadratkomplettering) och partialbråksuppdela."),
            steg("Faktorisera", K12.kvadkompl_text(*K12.koeff(N)[1:]) + "."),
            steg("Partialbråk", skriv(f) + " = 1/(" + poly(x - q) + ") " + MINUS + " 1/(" + poly(x - p)
                 + ")  (ansats A/(" + poly(x - q) + ") + B/(" + poly(x - p) + "), koefficientjämförelse)."),
            steg("Integrera", "[ln|" + poly(x - q) + "| " + MINUS + " ln|" + poly(x - p) + "|]_{" + tal(a)
                 + "}^{" + tal(b) + "} = ln(" + tal(b - q) + "/" + tal(b - p) + ") " + MINUS + " ln("
                 + tal(a - q) + "/" + tal(a - p) + ")."),
            steg("Förenkla", "= " + vtext(v) + "."),
            steg("Svar", vtext(v)),
        ]
        vis = [{"typ": "int", "under": tal(a), "over": tal(b)}, R.frac_del(tal(d), poly(N)),
               {"typ": "text", "text": "dx"}]
    else:
        p = rng.randint(-3, 3)
        q = rng.choice([1, 1, 2, 3])
        N = expand((x + p) ** 2 + q ** 2)
        c = q * nz(rng, 1, 3)
        f = c / N
        a = -p
        b = -p + q * rng.choice([1, 1])
        if rng.random() < 0.5:
            a = -p - q
        F = Rational(c, q) * atan((x + p) / q)
        v = simplify(F.subs(x, b) - F.subs(x, a))
        stegs = [
            steg("Ledtråd", "Nämnaren saknar reella nollställen: kvadratkomplettera och byt variabel."),
            steg("Kvadratkomplettera", K12.kvadkompl_text(2 * p, p ** 2 + q ** 2) + "."),
            steg("Variabelbyte", "[ t = " + poly(x + p) + ", dt = dx; x = " + tal(a) + " ⇒ t = " + tal(a + p)
                 + ", x = " + tal(b) + " ⇒ t = " + tal(b + p) + " ]  ger ∫ " + tal(c) + "/(t² + "
                 + str(q ** 2) + ") dt."),
            steg("Integrera", "[" + tal(Rational(c, q)) + " arctan(t/" + str(q) + ")]_{" + tal(a + p) + "}^{"
                 + tal(b + p) + "} = " + vtext(v) + "."),
            steg("Svar", vtext(v)),
        ]
        vis = [{"typ": "int", "under": tal(a), "over": tal(b)}, R.frac_del(tal(c), poly(N)),
               {"typ": "text", "text": "dx"}]
    kontrollera(a, b, f, v)
    return uppgift("Partialbråk och arctan", 3, "Beräkna integralen.", vis,
                   uppgiftstext("Beräkna", a, b, f), [falt_varde("svar", "Integralens värde", v)], stegs)


# ---------------------------------------------------------------- register

MALLAR = {
    "insattning": mall_insattning,
    "area_tecken": mall_area_tecken,
    "huvudsats": mall_huvudsats,
    "variabelbyte_grans": mall_variabelbyte_grans,
    "partial_grans": mall_partial_grans,
    "generaliserad_oo": mall_generaliserad_oo,
    "generaliserad_punkt": mall_generaliserad_punkt,
    "jamforelse": mall_jamforelse,
    "partialbrak_grans": mall_partialbrak_grans,
}

NIVAER = {
    1: ["insattning", "area_tecken"],
    2: ["huvudsats", "variabelbyte_grans", "partial_grans", "generaliserad_oo"],
    3: ["generaliserad_punkt", "jamforelse", "partialbrak_grans"],
}


def generera(mall=None, niva=None, seed=None, forsok=80):
    rng = random.Random(seed)
    if mall is None:
        mall = rng.choice(NIVAER[niva] if niva else list(MALLAR))
    for _ in range(forsok):
        try:
            u = MALLAR[mall](rng)
            u["id"] = mall
            return u
        except KontrollFel:
            continue
    raise RuntimeError("kunde inte skapa en kontrollerad uppgift för " + mall)


# ------------------------------------------------------------- tolka svar

def ratta_generaliserad(kf, text):
    s = text.strip().lower()
    if re.fullmatch(r"(divergent|div|divergerar|saknas|∞|oo|inf|-oo|−∞)\.?", s):
        if kf["varde"] == DIVERGENT:
            return {"status": "ratt", "meddelande": "Rätt! Integralen är divergent."}
        return {"status": "fel", "meddelande": "Integralen är konvergent. Räkna ∫ upp till X (eller "
                                               "från ε) och undersök gränsvärdet igen."}
    s = re.sub(r"^(konvergent|konvergerar)[,:]?\s*(värdet|=)?\s*", "", s)
    if kf["varde"] == DIVERGENT:
        try:
            K8.tolka(s)
        except Exception:
            return {"status": "tolkningsfel", "meddelande": "Skriv ett exakt värde eller divergent."}
        return {"status": "fel", "meddelande": "Integralen är divergent: gränsvärdet blir oändligt. "
                                               "Sätt aldrig in ∞ direkt, räkna med X eller ε."}
    return K8.ratta_exakt({"varde": kf["varde"], "fel": kf.get("fel", [])}, s)


def ratta_val(kf, text):
    if text == kf["ratt"]:
        return {"status": "ratt", "meddelande": "Rätt!"}
    return {"status": "fel", "meddelande": kf.get("medd", "Inte rätt.")}


RATTARE = {"exakt": K8.ratta_exakt, "derivata": K10.ratta_derivata,
           "generaliserad": ratta_generaliserad, "val": ratta_val}


# --------------------------------------------------- gränssnitt mot webbsidan

def info_json():
    return json.dumps(KAPITEL, ensure_ascii=False)


def generera_json(mall=None, niva=None):
    return json.dumps(generera(mall=mall or None, niva=int(niva) if niva else None),
                      ensure_ascii=False)


def ratta(u, svar):
    ut = {}
    for f in u["falt"]:
        text = (svar.get(f["id"]) or "").strip()
        if not text:
            ut[f["id"]] = {"status": "tomt", "meddelande": ""}
            continue
        kf = u["facit"][f["id"]]
        ut[f["id"]] = RATTARE[kf["typ"]](kf, text)
    return ut


def ratta_json(uppgift_json, svar_json):
    return json.dumps(ratta(json.loads(uppgift_json), json.loads(svar_json)),
                      ensure_ascii=False)


if __name__ == "__main__":
    for namn in MALLAR:
        u = generera(mall=namn, seed=3)
        print("=" * 70)
        print(u["mall"], "(nivå", str(u["niva"]) + ")")
        print("Uppgift:", u["uppgift_text"])
        for s_ in u["steg"]:
            print("  -", s_["rubrik"] + ":", s_["text"])
        print("  facit:", {k: v.get("varde", v.get("ratt", v.get("uttryck"))) for k, v in u["facit"].items()})
