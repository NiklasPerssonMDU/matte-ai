"""Uppgiftsmallar: kapitel 10, Derivator.

Bygger på kursbokens kapitel 10 (sammanfattat i metoder/kap10_derivator.md):
derivatans definition, tangent och normal, räknereglerna för summa, produkt och kvot,
kedjeregeln, derivatorna av de elementära funktionerna (Sats 10.5), implicit
derivering, stationära punkter med teckentabell, största och minsta värde på ett
kompakt intervall och asymptoter (k = lim f(x)/x, m = lim (f(x) − kx)). Varje mall
skriver lösningen med bokens metod och kontrollerar facit med SymPy.

l'Hôpitals regel används inte (kursen använder den inte). Andragradsuttryck
faktoriseras med kvadratkomplettering.

Körs både lokalt (python3 kap10.py) och i webbläsaren via Pyodide.
"""

import json
import random
import re

from sympy import (E, Rational, S, Symbol, atan, cos, diff, exp, expand, factor, limit, log,
                   oo, simplify, sin, sqrt, srepr, sympify)

import kap07 as K7
import kap08 as K8
import kap09 as K9
import rationella as R
from rationella import MINUS, KontrollFel, poly, steg, tal, x

h = Symbol("h")
y = Symbol("y")

KAPITEL = {
    "id": "kap10",
    "namn": "Kapitel 10 – Derivator",
    "prompt": "kap10_derivator.md",
    "nivaer": {
        "1": "1 – derivatans definition, deriveringsregler, tangent och normal",
        "2": "2 – produkt- och kvotregeln, kedjeregeln, stationära punkter",
        "3": "3 – implicit derivering, största/minsta värde, asymptoter",
    },
}

SUPMAP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


# ---------------------------------------------------------------- formatering

def skriv(e):
    """Ett uttryck i x som läsbar text: 3x² − 2eˣ, (x² + 1)³, ln(x² + 1)."""
    t = str(e)
    t = (t.replace("exp(", "e^(").replace("log(", "ln(").replace("atan(", "arctan(")
         .replace("sqrt(", "√("))
    t = t.replace("**", "^")
    t = re.sub(r"e\^\(x\)", "eˣ", t)
    t = re.sub(r"\^(\d+)(?![\d/.])", lambda m: m.group(1).translate(SUPMAP), t)
    t = re.sub(r"\^\((-\d+)\)", lambda m: m.group(1).translate(SUPMAP), t)
    t = re.sub(r"(\d)\*(?=[a-zA-Z(√e])", r"\1", t)
    t = t.replace(")*(", ")(").replace("*", "·")
    t = re.sub(r"(\w)\(x\)", lambda m: m.group(0), t)
    t = t.replace("sin(x)", "sin x").replace("cos(x)", "cos x").replace("ln(x)", "ln x")
    t = re.sub(r"√\((\w)\)", r"√\1", t)
    t = t.replace("-", MINUS)
    return t


def par_s(e):
    """Uttryck i parentes om det är en summa eller negativt (för produkter i steg)."""
    t = skriv(e)
    return "(" + t + ")" if (S(e).is_Add or t.startswith(MINUS)) else t


def enpunkt(k, a, fa):
    """y − f(a) = k(x − a) med rätt tecken."""
    def minus(v):
        v = S(v)
        return (" + " + tal(-v)) if v < 0 else (" " + MINUS + " " + tal(v)) if v != 0 else ""
    kt = tal(k) if S(k).is_integer else "(" + tal(k) + ")"
    return "y" + minus(fa) + " = " + kt + "(x" + minus(a) + ")"


def asc(e):
    return K9.asc(e)


def vtext(v):
    return K9.vtext(v)


def visa_text(t):
    return {"typ": "text", "text": t}


def rad_linje(k, m):
    """y = kx + m som text."""
    return "y = " + (poly(k * x + m) if (k * x + m) != 0 else "0")


def linje_text(k, m):
    k, m = S(k), S(m)
    if k.is_integer:
        return "y = " + (poly(k * x + m) if (k * x + m) != 0 else "0")
    p, q = abs(k.p), k.q
    kt = (MINUS if k < 0 else "") + ("" if p == 1 else str(p)) + "x/" + str(q)
    mt = "" if m == 0 else ((" + " if m > 0 else " " + MINUS + " ") + tal(abs(m)))
    return "y = " + kt + mt


# ------------------------------------------------------------------- fälttyper

TIPS_DER = ("Skriv derivatan, t.ex. 6x^2 - 2e^x, 2x*e^x + x^2*e^x eller cos(3x)*3. "
            "Skriv sin(x)^2 för sin²x. Du behöver inte förenkla.")
TIPS_LINJE = "Skriv linjens ekvation, t.ex. y = 4x - 4 eller y = -x/4 + 9/2."
TIPS_LISTA = "Skriv x-värdena med komma emellan, t.ex. -2, 0. Skriv inga om det inte finns några."
TIPS_TAL = "Svara exakt, t.ex. 3/2, -1/sqrt(3) eller 4e^(-2)."


def falt_derivata(fid, etikett, d, fel=()):
    return ({"id": fid, "etikett": etikett, "typ": "text", "platshallare": "t.ex. 6x^2 - 2e^x",
             "tips": TIPS_DER},
            {"typ": "derivata", "uttryck": srepr(d), "fel": [[srepr(u), m] for u, m in fel]})


def falt_linje(fid, etikett, uttr, var="y", fel=()):
    return ({"id": fid, "etikett": etikett, "typ": "text",
             "platshallare": "t.ex. " + ("y = 4x - 4" if var == "y" else "x = 2"),
             "tips": TIPS_LINJE if var == "y" else "Skriv t.ex. x = 2."},
            {"typ": "linje", "var": var, "uttryck": srepr(S(uttr)),
             "fel": [[srepr(S(u)), m] for u, m in fel]})


def falt_lista(fid, etikett, varden, medd=""):
    return ({"id": fid, "etikett": etikett, "typ": "text", "platshallare": "t.ex. -2, 0 eller inga",
             "tips": TIPS_LISTA},
            {"typ": "lista", "varden": [srepr(S(v)) for v in varden], "medd": medd})


def falt_tal(fid, etikett, v, fel=()):
    beskr, kf = K8.falt_tal(fid, etikett, v, platshallare="t.ex. 3/2", tips=TIPS_TAL, fel=fel)
    return beskr, kf


def uppgift(mall, niva, instruktion, visning, uppgift_text, falt, stegs):
    return K7.uppgift(mall, niva, instruktion, visning, uppgift_text, falt, stegs)


def kontrollera_derivata(f, d):
    if simplify(diff(f, x) - d) != 0:
        raise KontrollFel("derivatan stämmer inte")


# ---------------------------------------------------------------- nivå 1

def mall_definition(rng):
    """Nivå 1: f'(a) med derivatans definition (Definition 10.1)."""
    a = rng.randint(-3, 3)
    if rng.random() < 0.7:
        p = R.slumpa_nollskilt(rng, -3, 3)
        q = rng.randint(-5, 5)
        r = rng.randint(-5, 5)
        f = p * x ** 2 + q * x + r
        fa = f.subs(x, a)
        diffq = expand(f.subs(x, a + h) - fa)
        kvot = expand(diffq / h)
        v = kvot.subs(h, 0)
        ft = poly(f)
        stegs = [
            steg("Ledtråd", "Använd definitionen f'(a) = lim_{h→0} (f(a + h) " + MINUS
                 + " f(a))/h med a = " + tal(a) + "."),
            steg("Differensen", "f(" + tal(a) + " + h) " + MINUS + " f(" + tal(a) + ") = "
                 + skriv(diffq) + " = h(" + skriv(kvot) + ")."),
            steg("Differenskvoten", "(f(" + tal(a) + " + h) " + MINUS + " f(" + tal(a) + "))/h = "
                 + skriv(kvot) + " för h ≠ 0."),
            steg("Gränsvärdet", "Då h → 0 går differenskvoten mot " + tal(v) + ", så f'("
                 + tal(a) + ") = " + tal(v) + "."),
        ]
    else:
        c = rng.choice([1, 2, 3, -1, -2])
        if a == 0:
            raise KontrollFel("a får inte vara 0")
        f = Rational(c) / x
        ft = (str(c) if c > 0 else MINUS + str(-c)) + "/x"
        v = Rational(-c, a * a)
        stegs = [
            steg("Ledtråd", "Använd definitionen f'(a) = lim_{h→0} (f(a + h) " + MINUS
                 + " f(a))/h med a = " + tal(a) + ". Skriv differensen på gemensamt bråkstreck."),
            steg("Differensen", tal(c) + "/(" + tal(a) + " + h) " + MINUS + " " + tal(c) + "/"
                 + K9.kvot_text(1, a).split("/")[1] + " = (" + tal(c * a) + " " + MINUS + " "
                 + tal(c) + "(" + tal(a) + " + h))/(" + tal(a) + "(" + tal(a) + " + h)) = "
                 + tal(-c) + "h/(" + tal(a) + "(" + tal(a) + " + h))."),
            steg("Differenskvoten", "Dela med h: " + tal(-c) + "/(" + tal(a) + "(" + tal(a)
                 + " + h)) för h ≠ 0."),
            steg("Gränsvärdet", "Då h → 0 går kvoten mot " + tal(-c) + "/" + K9.kvot_text(
                a * a, 1).split("/")[0] + " = " + tal(v) + ", så f'(" + tal(a) + ") = "
                 + tal(v) + "."),
        ]
    kontrollera_derivata(f, diff(f, x))
    if simplify(diff(f, x).subs(x, a) - v) != 0:
        raise KontrollFel("f'(a) stämmer inte")
    stegs.append(steg("Svar", "f'(" + tal(a) + ") = " + tal(v)))
    return uppgift("Derivatans definition", 1,
                   "Bestäm f'(" + tal(a) + ") med hjälp av derivatans definition.",
                   [visa_text("f(x) = " + ft)],
                   "Bestäm f'(" + tal(a) + ") med derivatans definition för f(x) = " + asc(f) + ".",
                   [falt_tal("svar", "f'(" + tal(a) + ")", v)], stegs)


GRUNDTERMER = [
    ("pot", None), ("pot", None), ("rot", sqrt(x)), ("inv", 1 / x), ("inv2", x ** -2),
    ("exp", exp(x)), ("ln", log(x)), ("sin", sin(x)), ("cos", cos(x)),
]

REGLER = {
    "pot": "Dxᵃ = axᵃ⁻¹ (10.12)",
    "rot": "√x = x^(1/2), så D√x = (1/2)x^(−1/2) = 1/(2√x)",
    "inv": "1/x = x⁻¹, så D(1/x) = −x⁻² = −1/x²",
    "inv2": "1/x² = x⁻², så D(1/x²) = −2x⁻³ = −2/x³",
    "exp": "Deˣ = eˣ (10.8)",
    "ln": "D ln x = 1/x (10.9)",
    "sin": "D sin x = cos x (10.13)",
    "cos": "D cos x = −sin x (10.14)",
}


def mall_grundregler(rng):
    """Nivå 1: summa av elementära termer, derivera term för term (Sats 10.5, (10.6))."""
    antal = rng.choice([2, 3, 3])
    val = rng.sample(range(len(GRUNDTERMER)), antal)
    f = S(0)
    anv = []
    for i in val:
        typ, t = GRUNDTERMER[i]
        c = R.slumpa_nollskilt(rng, -5, 5)
        if typ == "pot":
            t = x ** rng.randint(2, 5)
        f += c * t
        anv.append(typ)
    f += rng.randint(-6, 6)
    d = diff(f, x)
    kontrollera_derivata(f, d)
    regler = "; ".join(REGLER[t] for t in dict.fromkeys(anv))
    stegs = [
        steg("Ledtråd", "Derivera term för term. Konstanta faktorer följer med (10.6), och "
                        "derivatan av en konstant är 0."),
        steg("Regler", regler + "."),
        steg("Derivera", "f'(x) = " + skriv(d) + "."),
        steg("Svar", "f'(x) = " + skriv(d)),
    ]
    return uppgift("Deriveringsregler", 1, "Derivera funktionen.",
                   [visa_text("f(x) = " + skriv(f))],
                   "Derivera f(x) = " + asc(f) + ".",
                   [falt_derivata("svar", "f'(x)", d)], stegs)


def mall_tangent(rng):
    """Nivå 1: tangent och normal i en punkt (y − f(a) = f'(a)(x − a))."""
    a = rng.randint(-3, 3)
    grad = rng.choice([2, 2, 3])
    lead = R.slumpa_nollskilt(rng, -2, 2)
    f = lead * x ** grad + sum(rng.randint(-4, 4) * x ** k for k in range(grad))
    fa = f.subs(x, a)
    k = diff(f, x).subs(x, a)
    if k == 0:
        raise KontrollFel("vågrät tangent, normalen blir lodrät")
    tang = expand(fa + k * (x - a))
    norm = expand(fa - (x - a) / k)
    stegs = [
        steg("Ledtråd", "Tangentens lutning är f'(" + tal(a) + "). Använd enpunktsformeln "
                        "y " + MINUS + " f(a) = f'(a)(x " + MINUS + " a). Normalen har "
                        "lutningen " + MINUS + "1/f'(a)."),
        steg("Punkten", "f(" + tal(a) + ") = " + tal(fa) + ", så punkten är (" + tal(a) + ", "
             + tal(fa) + ")."),
        steg("Lutningen", "f'(x) = " + poly(diff(f, x)) + ", så f'(" + tal(a) + ") = " + tal(k)
             + "."),
        steg("Tangenten", enpunkt(k, a, fa) + ", dvs. " + linje_text(k, tang.subs(x, 0)) + "."),
        steg("Normalen", "Normalens lutning är " + MINUS + "1/f'(" + tal(a) + ") = "
             + tal(-1 / S(k)) + ": " + enpunkt(-1 / S(k), a, fa) + ", dvs. "
             + linje_text(-1 / S(k), norm.subs(x, 0)) + "."),
    ]
    fel_t = [(expand(fa + k * x), "Lutningen stämmer, men linjen ska gå genom punkten ("
                                  + tal(a) + ", " + tal(fa) + ").")]
    fel_n = [(expand(fa + k * (x - a)), "Det där är tangenten. Normalen har lutningen "
                                        + MINUS + "1/f'(a)."),
             (expand(fa + (x - a) / k), "Kontrollera tecknet: normalens lutning är "
                                        + MINUS + "1/f'(a).")]
    return uppgift("Tangent och normal", 1,
                   "Bestäm tangentens och normalens ekvation i punkten där x = " + tal(a) + ".",
                   [visa_text("y = " + poly(f) + ",  x = " + tal(a))],
                   "Bestäm tangenten och normalen till y = " + asc(f) + " i punkten där x = "
                   + tal(a) + ".",
                   [falt_linje("tangent", "Tangenten", tang, fel=fel_t),
                    falt_linje("normal", "Normalen", norm, fel=fel_n)], stegs)


# ---------------------------------------------------------------- nivå 2

def _faktor(rng, typ):
    if typ == "pot":
        n = rng.randint(2, 4)
        return x ** n
    if typ == "lin":
        return R.slumpa_nollskilt(rng, -3, 3) * x + R.slumpa_nollskilt(rng, -5, 5)
    return {"exp": exp(x), "ln": log(x), "sin": sin(x), "cos": cos(x)}[typ]


def mall_produkt_kvot(rng):
    """Nivå 2: produktregeln (10.3) eller kvotregeln (10.4)."""
    if rng.random() < 0.5:
        f1 = _faktor(rng, rng.choice(["pot", "pot", "lin"]))
        f2 = _faktor(rng, rng.choice(["exp", "ln", "sin", "cos"]))
        F = f1 * f2
        d = diff(F, x)
        regel = "produktregeln D(f·g) = f'·g + f·g' (10.3)"
        tillamp = ("f'(x) = " + par_s(diff(f1, x)) + " · " + par_s(f2) + " + " + par_s(f1)
                   + " · " + par_s(diff(f2, x)))
        fel = [(diff(f1, x) * diff(f2, x), "Derivatan av en produkt är inte produkten av "
                                            "derivatorna. Använd produktregeln.")]
        namn = "Produktregeln"
        visning = [visa_text("f(x) = " + skriv(F))]
    else:
        typ = rng.choice(["linlin", "exppot", "linkvad"])
        if typ == "linlin":
            a, b = R.slumpa_nollskilt(rng, -4, 4), rng.randint(-5, 5)
            c, dd = R.slumpa_nollskilt(rng, -3, 3), R.slumpa_nollskilt(rng, -5, 5)
            if a * dd - b * c == 0:
                raise KontrollFel("kvoten är konstant")
            T, N = a * x + b, c * x + dd
        elif typ == "exppot":
            T, N = exp(x), x ** rng.randint(1, 3)
        else:
            T = x + rng.randint(-4, 4)
            N = x ** 2 + rng.randint(1, 5)
        F = T / N
        d = diff(F, x)
        regel = "kvotregeln D(f/g) = (f'·g − f·g')/g² (10.4)"
        tillamp = ("f'(x) = (" + par_s(diff(T, x)) + " · " + par_s(N) + " " + MINUS + " "
                   + par_s(T) + " · " + par_s(diff(N, x)) + ")/" + par_s(N) + "²")
        fel = [((diff(T, x) * N + T * diff(N, x)) / N ** 2,
                "Kontrollera tecknet i täljaren: kvotregeln har ett minustecken."),
               (diff(T, x) / diff(N, x), "Derivatan av en kvot är inte kvoten av derivatorna. "
                                         "Använd kvotregeln.")]
        namn = "Kvotregeln"
        visning = [visa_text("f(x) ="), R.frac_del(skriv(T), skriv(N))]
    kontrollera_derivata(F, d)
    forenklad = factor(simplify(d))
    stegs = [
        steg("Ledtråd", "Använd " + regel + "."),
        steg(namn, tillamp + "."),
        steg("Förenkla", "f'(x) = " + skriv(forenklad) + "."),
        steg("Svar", "f'(x) = " + skriv(forenklad)),
    ]
    return uppgift(namn, 2, "Derivera funktionen.", visning,
                   "Derivera f(x) = " + asc(F) + ".",
                   [falt_derivata("svar", "f'(x)", d, fel)], stegs)


def mall_kedja(rng):
    """Nivå 2: kedjeregeln (Sats 10.3): yttre derivata gånger inre derivata."""
    typ = rng.choice(["pot", "exp", "ln", "sin", "cos", "arctan", "rot"])
    a = R.slumpa_nollskilt(rng, -4, 4)
    b = R.slumpa_nollskilt(rng, -5, 5)
    if typ in ("pot", "rot", "ln"):
        g = a * x ** 2 + b if typ != "ln" or True else a * x + b
        if typ == "ln":
            g = x ** 2 + abs(b)
        if typ == "rot":
            g = x ** 2 + abs(b)
    else:
        g = a * x + b if rng.random() < 0.5 else a * x ** 2
    n = rng.randint(2, 5)
    yttre = {"pot": lambda u: u ** n, "exp": exp, "ln": log, "sin": sin, "cos": cos,
             "arctan": atan, "rot": sqrt}[typ]
    yttre_d = {"pot": "D(u" + str(n).translate(SUPMAP) + ") = " + str(n) + "u"
                      + str(n - 1).translate(SUPMAP).replace("¹", ""),
               "exp": "Deᵘ = eᵘ", "ln": "D ln u = 1/u", "sin": "D sin u = cos u",
               "cos": "D cos u = −sin u", "arctan": "D arctan u = 1/(1 + u²)",
               "rot": "D√u = 1/(2√u)"}[typ]
    F = yttre(g)
    d = diff(F, x)
    kontrollera_derivata(F, d)
    u = Symbol("u")
    ytd = diff(yttre(u), u).subs(u, g)
    stegs = [
        steg("Ledtråd", "Funktionen är sammansatt. Sätt u = " + skriv(g) + " (inre funktion). "
                        "Kedjeregeln: derivatan är yttre derivatan gånger inre derivatan."),
        steg("Yttre och inre", yttre_d + ", och den inre derivatan är D(" + skriv(g) + ") = "
             + skriv(diff(g, x)) + "."),
        steg("Kedjeregeln", "f'(x) = " + par_s(ytd) + " · " + par_s(diff(g, x)) + "."),
        steg("Svar", "f'(x) = " + skriv(simplify(d))),
    ]
    if diff(g, x) == 1 or diff(g, x) == -1:
        raise KontrollFel("inre derivatan ±1 gör kedjeregeln osynlig")
    fel = [(ytd, "Du har glömt den inre derivatan. Multiplicera med D(" + skriv(g) + ").")]
    return uppgift("Kedjeregeln", 2, "Derivera funktionen.",
                   [visa_text("f(x) = " + skriv(F))],
                   "Derivera f(x) = " + asc(F) + ".",
                   [falt_derivata("svar", "f'(x)", d, fel)], stegs)


def _teckentabell(punkter, tecken_fn, f_text_fn=None):
    """Teckentabell som text: x: … | f'(x): + 0 − 0 + | f(x): ↗ ↘ ↗."""
    pts = sorted(punkter)
    xs = []
    fp = []
    pil = []
    grans = [None] + pts + [None]
    for i in range(len(pts) + 1):
        lo, hi = grans[i], grans[i + 1]
        mitt = (lo + hi) / 2 if lo is not None and hi is not None else (
            (hi - 1) if lo is None and hi is not None else ((lo + 1) if lo is not None else 0))
        s = tecken_fn(mitt)
        fp.append("+" if s > 0 else MINUS)
        pil.append("↗" if s > 0 else "↘")
        if i < len(pts):
            xs.append(tal(pts[i]))
            fp.append("0")
            pil.append("")
    return ("x: " + "   ".join(xs) + "  |  f'(x): " + " ".join(fp) + "  |  f(x): "
            + " ".join(p for p in pil if p))


def mall_stationara(rng):
    """Nivå 2: stationära punkter och deras karaktär med teckentabell (10.5)."""
    typ = rng.choice(["kubisk", "kubisk", "kubisk", "exp", "terrass"])
    if typ == "kubisk":
        p, q = rng.sample(range(-4, 5), 2)
        if (p + q) % 2:
            raise KontrollFel("p + q ska vara jämnt")
        a = rng.choice([1, 1, -1, 2])
        d0 = rng.randint(-5, 5)
        f = a * (x ** 3 - Rational(3, 2) * (p + q) * x ** 2 + 3 * p * q * x) + d0
        fp = expand(diff(f, x))
        faktor_text = (poly(fp) + " = " + (tal(3 * a) if 3 * a != 1 else "") + "(" + poly(
            x ** 2 - (p + q) * x + p * q) + "), och " + K9.faktorisera_text(-(p + q), p * q))
        punkter = sorted([p, q])
        tecken = (lambda t: 3 * a * (t - p) * (t - q))
        lmax = [t for t in punkter if (a > 0) == (t == punkter[0])]
        lmin = [t for t in punkter if t not in lmax]
        terr = []
    elif typ == "exp":
        k = rng.choice([1, -1, 2, -2])
        f = x ** 2 * exp(k * x)
        fp = diff(f, x)
        faktor_text = ("f'(x) = 2x·" + skriv(exp(k * x)) + " + x²·" + skriv(k * exp(k * x))
                       + " = " + skriv(factor(fp)) + ". Eftersom " + skriv(exp(k * x))
                       + " > 0 avgörs tecknet av x(2 " + ("+ " if k > 0 else MINUS + " ")
                       + (str(abs(k)) if abs(k) != 1 else "") + "x)")
        punkter = sorted([S(0), Rational(-2, k)])
        tecken = (lambda t: t * (2 + k * t))
        lmin = [S(0)]
        lmax = [Rational(-2, k)]
        terr = []
    else:
        p = rng.randint(-3, 3)
        a = rng.choice([1, -1, 2])
        d0 = rng.randint(-5, 5)
        f = expand(a * (x - p) ** 3 + d0)
        fp = expand(diff(f, x))
        faktor_text = poly(fp) + " = " + tal(3 * a) + "(x " + (MINUS + " " + str(p) if p > 0
                                                              else "+ " + str(-p)) + ")²" \
            if p != 0 else poly(fp) + " = " + tal(3 * a) + "x²"
        punkter = [p]
        tecken = (lambda t: 3 * a)
        lmax, lmin, terr = [], [], [p]
    kontrollera_derivata(f, fp)
    for t in punkter:
        if simplify(fp.subs(x, t)) != 0:
            raise KontrollFel("punkten är inte stationär")
    tab = _teckentabell(punkter, lambda t: float(tecken(t)))
    if typ == "terrass":
        karaktar = ("f'(x) har samma tecken på båda sidor om x = " + tal(p)
                    + ", så punkten är en terrasspunkt. Funktionen saknar lokala extrempunkter.")
    else:
        karaktar = ("Där f' byter tecken från + till " + MINUS + " är det en lokal maximipunkt, "
                    "och från " + MINUS + " till + en lokal minimipunkt: lokal max i x = "
                    + ", ".join(tal(t) for t in lmax) + ", lokal min i x = "
                    + ", ".join(tal(t) for t in lmin) + ".")
    stegs = [
        steg("Ledtråd", "Derivera, faktorisera derivatan och lös f'(x) = 0. Undersök sedan "
                        "derivatans tecken på båda sidor om varje stationär punkt."),
        steg("Derivera", "f'(x) = " + skriv(fp) + "."),
        steg("Faktorisera", faktor_text + "."),
        steg("Stationära punkter", "f'(x) = 0 för x = " + ", ".join(tal(t) for t in punkter)
             + "."),
        steg("Teckentabell", tab),
        steg("Karaktär", karaktar),
    ]
    falt = [falt_lista("max", "Lokala maximipunkter (x-värden)", lmax),
            falt_lista("min", "Lokala minimipunkter (x-värden)", lmin),
            falt_lista("terrass", "Terrasspunkter (x-värden)", terr)]
    return uppgift("Stationära punkter", 2,
                   "Bestäm de stationära punkterna och avgör deras karaktär.",
                   [visa_text("f(x) = " + skriv(f))],
                   "Bestäm de lokala extrempunkterna och eventuella terrasspunkter till f(x) = "
                   + asc(f) + ".", falt, stegs)


# ---------------------------------------------------------------- nivå 3

def mall_implicit(rng):
    """Nivå 3: implicit derivering i en punkt på kurvan (som bokens x² + y² = 1)."""
    typ = rng.choice(["ellips", "blandad"])
    x0 = R.slumpa_nollskilt(rng, -3, 3)
    y0 = R.slumpa_nollskilt(rng, -3, 3)
    if typ == "ellips":
        a, b = rng.randint(1, 4), rng.randint(1, 4)
        F = a * x ** 2 + b * y ** 2
        derivering = (tal(2 * a) + "x + " + tal(2 * b) + "y·y' = 0")
    else:
        kk = R.slumpa_nollskilt(rng, -3, 3)
        F = x ** 2 + kk * x * y + y ** 2
        derivering = ("2x + " + tal(kk) + "(y + x·y') + 2y·y' = 0")
        derivering = derivering.replace("+ " + MINUS, MINUS + " ")
    C = F.subs({x: x0, y: y0})
    Fx, Fy = diff(F, x), diff(F, y)
    if Fy.subs({x: x0, y: y0}) == 0 or C <= 0:
        raise KontrollFel("y' är inte definierad i punkten")
    v = Rational(-Fx.subs({x: x0, y: y0}), Fy.subs({x: x0, y: y0}))
    kurva = K8.R.poly(F.subs(y, Symbol("Y"))).replace("Y", "y") if False else (
        str(F).replace("**2", "²").replace("*", "").replace("-", MINUS))
    stegs = [
        steg("Ledtråd", "Betrakta y som en funktion av x, y = y(x), och derivera båda leden med "
                        "avseende på x. Kedjeregeln ger D(y²) = 2y·y'"
             + (", och produktregeln ger D(xy) = y + x·y'." if typ == "blandad" else ".")),
        steg("Derivera", derivering + "."),
        steg("Sätt in punkten", "x = " + tal(x0) + ", y = " + tal(y0) + " ger "
             + tal(Fx.subs({x: x0, y: y0}))
             + (" + " if Fy.subs({x: x0, y: y0}) > 0 else " " + MINUS + " ")
             + tal(abs(Fy.subs({x: x0, y: y0}))) + "y' = 0."),
        steg("Lös ut y'", "y' = " + tal(v) + "."),
        steg("Svar", "Lutningen är y' = " + tal(v) + "."),
    ]
    return uppgift("Implicit derivering", 3,
                   "Bestäm y' i punkten (" + tal(x0) + ", " + tal(y0) + ") på kurvan.",
                   [visa_text(kurva + " = " + tal(C) + ",  punkten (" + tal(x0) + ", " + tal(y0)
                              + ")")],
                   "Bestäm y' i punkten (" + str(x0) + ", " + str(y0) + ") på kurvan "
                   + asc(F) + " = " + str(C) + ".",
                   [falt_tal("svar", "y' i punkten", v,
                             fel=[(-v, "Fel tecken. Kontrollera när du löser ut y'.")])],
                   stegs)


def mall_maxmin(rng):
    """Nivå 3: största och minsta värde på ett kompakt intervall (Anm. 10.6)."""
    p, q = rng.sample(range(-3, 4), 2)
    if (p + q) % 2:
        raise KontrollFel("p + q ska vara jämnt")
    a = rng.choice([1, -1])
    d0 = rng.randint(-4, 4)
    f = a * (x ** 3 - Rational(3, 2) * (p + q) * x ** 2 + 3 * p * q * x) + d0
    L = rng.randint(min(p, q) - 2, min(p, q))
    U = rng.randint(max(p, q) - 1, max(p, q) + 2)
    if U <= L:
        raise KontrollFel("tomt intervall")
    inne = [t for t in sorted([p, q]) if L < t < U]
    kand = [S(L)] + [S(t) for t in inne] + [S(U)]
    varden = {t: f.subs(x, t) for t in kand}
    if any(not v.is_Rational for v in varden.values()):
        raise KontrollFel("icke-rationella värden")
    mx, mn = max(varden.values()), min(varden.values())
    if mx == mn:
        raise KontrollFel("konstant")
    fp = expand(diff(f, x))
    stegs = [
        steg("Ledtråd", "f är kontinuerlig på det slutna intervallet, så största och minsta "
                        "värde finns. Jämför f i de stationära punkterna i intervallet och i "
                        "ändpunkterna."),
        steg("Stationära punkter", "f'(x) = " + poly(fp) + " = " + tal(3 * a) + "("
             + poly(x ** 2 - (p + q) * x + p * q) + "); " + K9.faktorisera_text(-(p + q), p * q)
             + ". Alltså x = " + tal(min(p, q)) + " och x = "
             + tal(max(p, q)) + (", varav " + (", ".join(tal(t) for t in inne) if inne else
                                               "ingen") + " ligger inne i intervallet."
                                 if len(inne) < 2 else ".")),
        steg("Jämför", ", ".join("f(" + tal(t) + ") = " + tal(v) for t, v in varden.items())
             + "."),
        steg("Svar", "Största värdet är " + tal(mx) + " och minsta värdet är " + tal(mn) + "."),
    ]
    iv = "[" + tal(L) + ", " + tal(U) + "]"
    return uppgift("Största och minsta värde", 3,
                   "Bestäm största och minsta värde av f på intervallet " + iv + ".",
                   [visa_text("f(x) = " + poly(f) + ",  " + tal(L) + " ≤ x ≤ " + tal(U))],
                   "Bestäm största och minsta värde av f(x) = " + asc(f) + " då "
                   + str(L) + " <= x <= " + str(U) + ".",
                   [falt_tal("max", "Största värdet", mx),
                    falt_tal("min", "Minsta värdet", mn)], stegs)


def mall_asymptoter(rng):
    """Nivå 3: lodrät och sned asymptot (k = lim f(x)/x, m = lim (f(x) − kx))."""
    p = rng.choice([1, 1, 2, -1])
    d0 = R.slumpa_nollskilt(rng, -4, 4)
    b = rng.randint(-5, 5)
    c = rng.randint(-6, 6)
    T = p * x ** 2 + b * x + c
    if T.subs(x, d0) == 0:
        raise KontrollFel("täljaren får inte vara 0 där nämnaren är 0")
    f = T / (x - d0)
    k = p
    m = b + p * d0
    if limit(f / x, x, oo) != k or limit(f - k * x, x, oo) != m:
        raise KontrollFel("asymptoten stämmer inte")
    rest = expand(T - k * x * (x - d0))
    stegs = [
        steg("Ledtråd", "Lodräta asymptoter söks där nämnaren är 0. För en sned asymptot "
                        "y = kx + m: k = lim f(x)/x och m = lim (f(x) " + MINUS + " kx) då "
                        "x → ±∞."),
        steg("Lodrät", "Nämnaren är 0 för x = " + tal(d0) + " men täljaren är " + tal(
            T.subs(x, d0)) + " ≠ 0 där, så f(x) → ±∞ då x → " + tal(d0)
             + ". Linjen x = " + tal(d0) + " är en lodrät asymptot."),
        steg("k", "f(x)/x = (" + poly(T) + ")/(x(" + poly(x - d0) + ")) → " + tal(k)
             + " då x → ±∞ (bryt ut x² i täljare och nämnare)."),
        steg("m", "f(x) " + MINUS + " " + K9.ax_text(k) + " = (" + poly(T) + " " + MINUS + " "
             + K9.ax_text(k) + "(" + poly(x - d0) + "))/(" + poly(x - d0) + ") = (" + poly(rest)
             + ")/(" + poly(x - d0) + ") → " + tal(m) + " då x → ±∞."),
        steg("Svar", "Lodrät asymptot x = " + tal(d0) + ", sned asymptot " + linje_text(k, m)
             + "."),
    ]
    return uppgift("Asymptoter", 3, "Bestäm funktionens lodräta och sneda asymptot.",
                   [visa_text("f(x) ="), R.frac_del(poly(T), poly(x - d0))],
                   "Bestäm alla asymptoter till f(x) = (" + asc(T) + ")/(" + asc(x - d0) + ").",
                   [falt_linje("lodrat", "Lodrät asymptot", d0, var="x"),
                    falt_linje("sned", "Sned asymptot", k * x + m,
                               fel=[(k * x, "k stämmer, men kontrollera m = lim (f(x) " + MINUS
                                     + " kx).")])], stegs)


# ---------------------------------------------------------------- register

MALLAR = {
    "definition": mall_definition,
    "grundregler": mall_grundregler,
    "tangent": mall_tangent,
    "produkt_kvot": mall_produkt_kvot,
    "kedja": mall_kedja,
    "stationara": mall_stationara,
    "implicit": mall_implicit,
    "maxmin": mall_maxmin,
    "asymptoter": mall_asymptoter,
}

NIVAER = {
    1: ["definition", "grundregler", "tangent"],
    2: ["produkt_kvot", "kedja", "stationara"],
    3: ["implicit", "maxmin", "asymptoter"],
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

PROVPUNKTER = [S("0.37"), S("1.3"), S("2.1"), S("0.8"), S("3.7"), S("-1.6"), S("-0.45")]


def _samma_funktion(a, b):
    """Samma funktion av x: symboliskt, annars numeriskt i flera punkter."""
    try:
        if simplify(a - b) == 0:
            return True
    except Exception:
        pass
    traffar = 0
    for t in PROVPUNKTER:
        try:
            fb = complex(b.subs(x, t).evalf(30))
            if abs(fb.imag) > 1e-12 or not abs(fb) < 1e100:
                continue
            fa = complex(a.subs(x, t).evalf(30))
        except Exception:
            continue
        if abs(fa - fb) > 1e-9 * max(1, abs(fb)):
            return False
        traffar += 1
    return traffar >= 3


def _rensa(text, prefix):
    t = text.strip()
    t = re.sub(prefix, "", t, flags=re.I).strip()
    return t


def ratta_derivata(kf, text):
    try:
        elev = K8.tolka(_rensa(text, r"^(f'\(x\)|f′\(x\)|y'|y′|d/dx.*?|df/dx|D\s*f\(x\))\s*=\s*"))
        if elev.free_symbols - {x}:
            raise ValueError
    except Exception:
        return {"status": "tolkningsfel",
                "meddelande": "Jag kunde inte läsa uttrycket. Skriv * mellan faktorer om det "
                              "behövs, t.ex. 2x*e^x, och sin(x)^2 för sin²x."}
    facit = sympify(kf["uttryck"])
    if _samma_funktion(elev, facit):
        return {"status": "ratt", "meddelande": "Rätt!"}
    for u, medd in kf.get("fel", []):
        if _samma_funktion(elev, sympify(u)):
            return {"status": "fel", "meddelande": medd}
    return {"status": "fel", "meddelande": "Inte rätt. Öppna nästa steg om du vill ha hjälp."}


def ratta_linje(kf, text):
    var = kf["var"]
    t = text.strip().replace(" ", "")
    m = re.match(r"^" + var + r"=(.+)$", t, flags=re.I)
    if not m:
        return {"status": "tolkningsfel",
                "meddelande": "Skriv linjen som " + ("y = kx + m, t.ex. y = 4x - 4."
                                                     if var == "y" else "x = tal, t.ex. x = 2.")}
    try:
        elev = K8.tolka(m.group(1))
        if elev.free_symbols - ({x} if var == "y" else set()):
            raise ValueError
    except Exception:
        return {"status": "tolkningsfel", "meddelande": "Jag kunde inte läsa uttrycket."}
    facit = sympify(kf["uttryck"])
    if simplify(elev - facit) == 0:
        return {"status": "ratt", "meddelande": "Rätt!"}
    for u, medd in kf.get("fel", []):
        if simplify(elev - sympify(u)) == 0:
            return {"status": "fel", "meddelande": medd}
    if var == "y" and simplify(diff(elev, x) - diff(facit, x)) == 0:
        return {"status": "fel", "meddelande": "Lutningen stämmer, men inte m-värdet."}
    return {"status": "fel", "meddelande": "Inte rätt. Öppna nästa steg om du vill ha hjälp."}


def ratta_lista(kf, text):
    t = text.strip().lower()
    facit = sorted(sympify(v) for v in kf["varden"])
    if re.fullmatch(r"(inga|ingen|inget|saknas|-|–|—)\.?", t):
        if not facit:
            return {"status": "ratt", "meddelande": "Rätt!"}
        return {"status": "fel", "meddelande": "Det finns minst en sådan punkt. Titta på "
                                               "teckentabellen."}
    try:
        delar = [d for d in re.split(r";|,(?!\d)|\boch\b", re.sub(r"\bx\s*=", " ", t)) if d.strip()]
        elev = sorted(K8.tolka(d) for d in delar)
    except Exception:
        return {"status": "tolkningsfel",
                "meddelande": "Skriv x-värdena med komma emellan, t.ex. -2, 0, eller inga."}
    if not facit:
        return {"status": "fel", "meddelande": "Det finns inga sådana punkter här."}
    if len(elev) == len(facit) and all(simplify(a - b) == 0 for a, b in zip(elev, facit)):
        return {"status": "ratt", "meddelande": "Rätt!"}
    return {"status": "fel", "meddelande": "Inte rätt. Kontrollera derivatans teckenbyten i "
                                           "teckentabellen."}


RATTARE = {"derivata": ratta_derivata, "linje": ratta_linje, "lista": ratta_lista,
           "exakt": K8.ratta_exakt}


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
        for s in u["steg"]:
            print("  -", s["rubrik"] + ":", s["text"])
