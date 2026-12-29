"""Uppgiftsmallar: kapitel 12, Primitiva funktioner.

Bygger på kursbokens kapitel 12 (sammanfattat i metoder/kap12_primitiva_funktioner.md):
elementära primitiver och linearitet, linjär inre funktion, variabelbyte med
hakparentes, partialintegration (f integreras, g deriveras), partialbråksuppdelning med
ansats och koefficientjämförelse, polynomdivision, andragradsnämnare via
kvadratkomplettering (ln + arctan), trigonometriska potenser och rotuttryck med
t = √(x + a). Varje mall skriver lösningen med bokens metod och kontrollerar med SymPy
att facit deriverat ger integranden.

Pq-formeln används inte: nämnare faktoriseras med kvadratkomplettering.

Körs både lokalt (python3 kap12.py) och i webbläsaren via Pyodide.
"""

import json
import random
import re

from sympy import (Abs, Rational, S, Symbol, atan, cos, diff, exp, expand, factor, integrate,
                   log, simplify, sin, sqrt, srepr, sympify)

import kap07 as K7
import kap08 as K8
import kap10 as K10
import rationella as R
from rationella import MINUS, KontrollFel, poly, steg, tal, x

t = Symbol("t")

KAPITEL = {
    "id": "kap12",
    "namn": "Kapitel 12 – Primitiva funktioner",
    "prompt": "kap12_primitiva_funktioner.md",
    "nivaer": {
        "1": "1 – elementära primitiver, linjär inre funktion",
        "2": "2 – variabelbyte, partialintegration, partialbråk",
        "3": "3 – polynomdivision och dubbelrot, arctan, trigonometriska potenser, rotuttryck",
    },
}

SUPMAP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


# ---------------------------------------------------------------- formatering

def _abs_till_streck(s):
    """Abs(…) → |…| (med balanserade parenteser)."""
    while "Abs(" in s:
        i = s.index("Abs(")
        j, djup = i + 4, 1
        while djup:
            djup += {"(": 1, ")": -1}.get(s[j], 0)
            j += 1
        s = s[:i] + "|" + s[i + 4:j - 1] + "|" + s[j:]
    return s


def skriv(e):
    """Ett uttryck i x som läsbar text: x³/3 − 2 ln|x − 1| + sin³x."""
    s = str(e)
    s = re.sub(r"(sin|cos)\(x\)\*\*(\d)", lambda m: m.group(1) + m.group(2).translate(SUPMAP)
               + "x", s)
    s = (s.replace("exp(", "e^(").replace("log(", "ln(").replace("atan(", "arctan(")
         .replace("sqrt(", "√("))
    s = s.replace("**", "^")
    s = re.sub(r"e\^\(x\)", "eˣ", s)
    s = re.sub(r"\^(\d+)(?![\d.])", lambda m: m.group(1).translate(SUPMAP), s)
    s = re.sub(r"\^\((-\d+)\)", lambda m: m.group(1).translate(SUPMAP), s)
    s = re.sub(r"(\d)\*(?=[a-zA-Z(√e|])", r"\1", s)
    s = s.replace(")*(", ")(").replace("*", "·")
    s = s.replace("sin(x)", "sin x").replace("cos(x)", "cos x").replace("ln(x)", "ln x").replace("arctan(x)", "arctan x")
    s = re.sub(r"√\((\w)\)", r"√\1", s)
    s = re.sub(r"(?<![a-zA-Z])pi(?![a-zA-Z])", "π", s)
    s = _abs_till_streck(s)
    s = re.sub(r"ln\(\|([^|]*)\|\)", r"ln|\1|", s)
    return s.replace("-", MINUS)


def asc(e):
    """Uttryck i x som inmatningsbar text (för uppgiftstexten och testerna)."""
    s = str(e).replace("**", "^").replace("exp(", "e^(").replace("log(", "ln(")
    s = s.replace("atan(", "arctan(")
    return s


def integral_text(f, par=False):
    st = skriv(f)
    return "∫ " + ("(" + st + ")" if S(f).is_Add or (par and st.startswith(MINUS)) else st) + " dx"


def visa_integral(f):
    return [{"typ": "text", "text": integral_text(f)}]


def visa_brak_integral(T, N):
    return [{"typ": "text", "text": "∫"}, R.frac_del(poly(T), poly(N)), {"typ": "text", "text": "dx"}]


def ptext(F):
    return skriv(F) + " + C"


# ------------------------------------------------------------------- fälttyp

TIPS_PRIM = ("Skriv en primitiv funktion, t.ex. x^3/3 - 2ln|x - 1| + C eller e^(2x)/2 + C. "
             "Skriv |…| eller abs(…) för absolutbelopp.")


def falt_primitiv(fid, etikett, f, F, fel=()):
    fel = [(u, m) for u, m in fel if not K10._samma_funktion(D(u), S(f))]
    return ({"id": fid, "etikett": etikett, "typ": "text", "platshallare": "t.ex. x^3/3 + C",
             "tips": TIPS_PRIM},
            {"typ": "primitiv", "integrand": srepr(S(f)), "primitiv": srepr(S(F)),
             "abs": S(F).has(Abs), "fel": [[srepr(S(u)), m] for u, m in fel]})


def uppgift(mall, niva, visning, f, F, stegs, fel=(), instruktion="Bestäm den primitiva funktionen."):
    return K7.uppgift(mall, niva, instruktion, visning, "Bestäm ∫ (" + asc(f) + ") dx.",
                      [falt_primitiv("svar", "∫ f(x) dx", f, F, fel)], stegs)


def D(F):
    """Derivatan, med d/dx ln|u| = u'/u (Abs tas bort före deriveringen)."""
    return diff(S(F).replace(Abs, lambda a: a), x)


def kontrollera(F, f):
    """Facit deriverat ska ge integranden."""
    try:
        d = simplify(D(F) - f)
    except Exception:
        d = None
    if d == 0:
        return
    if not K10._samma_funktion(D(F), S(f)):
        raise KontrollFel("primitiven stämmer inte")


def nz(rng, lo, hi):
    return R.slumpa_nollskilt(rng, lo, hi)


def faktor_text(a):
    """x − a som text."""
    return poly(x - a)


def kvadkompl_text(b, c):
    """x² + bx + c = (x + b/2)² + (c − b²/4) som text, med faktorisering om möjligt."""
    p = Rational(b, 2)
    rest = c - p ** 2
    kv = "(" + poly(x + p) + ")²" if p != 0 else "x²"
    if rest == 0:
        return poly(x ** 2 + b * x + c) + " = " + kv
    rad = poly(x ** 2 + b * x + c) + " = " + kv + (" + " if rest > 0 else " " + MINUS + " ") + tal(abs(rest))
    if rest < 0 and sqrt(-rest).is_Rational:
        r = sqrt(-rest)
        a1, a2 = -p + r, -p - r
        rad += " = (" + poly(x + p) + " " + MINUS + " " + tal(r) + ")(" + poly(x + p) + " + " + tal(r) + ") = (" \
               + poly(x - a1) + ")(" + poly(x - a2) + ")"
    return rad


# ---------------------------------------------------------------- nivå 1

ELEM = ["pot", "inv2", "rot", "inv", "exp", "cos", "sin", "atan"]


def mall_elementara(rng):
    """Nivå 1: summa av elementära termer, integrera term för term (Sats 12.2, (12.13))."""
    val = rng.sample(ELEM, 3)
    f, F, rader = S(0), S(0), []
    for typ in val:
        c = nz(rng, -6, 6)
        if typ == "pot":
            n = rng.randint(1, 5)
            c = (n + 1) * nz(rng, -3, 3) if rng.random() < 0.7 else c
            f += c * x ** n
            F += c * x ** (n + 1) / (n + 1)
            rader.append("∫ xⁿ dx = xⁿ⁺¹/(n + 1)")
        elif typ == "inv2":
            f += c / x ** 2
            F += -c / x
            rader.append("1/x² = x⁻² och ∫ x⁻² dx = x⁻¹/(−1) = −1/x")
        elif typ == "rot":
            c = 3 * nz(rng, -2, 2)
            f += c * sqrt(x)
            F += c * Rational(2, 3) * x ** Rational(3, 2)
            rader.append("√x = x^(1/2) och ∫ x^(1/2) dx = x^(3/2)/(3/2) = (2/3)x^(3/2)")
        elif typ == "inv":
            f += c / x
            F += c * log(Abs(x))
            rader.append("∫ 1/x dx = ln|x|")
        elif typ == "exp":
            f += c * exp(x)
            F += c * exp(x)
            rader.append("∫ eˣ dx = eˣ")
        elif typ == "cos":
            f += c * cos(x)
            F += c * sin(x)
            rader.append("∫ cos x dx = sin x")
        elif typ == "sin":
            f += c * sin(x)
            F += -c * cos(x)
            rader.append("∫ sin x dx = −cos x")
        else:
            f += c / (1 + x ** 2)
            F += c * atan(x)
            rader.append("∫ 1/(1 + x²) dx = arctan x")
    kontrollera(F, f)
    stegs = [
        steg("Ledtråd", "Integrera term för term och bryt ut konstanta faktorer (12.13)–(12.14). "
                        "Skriv rötter och 1/xⁿ som potenser först."),
        steg("Formler", "; ".join(rader) + "."),
        steg("Integrera", integral_text(f) + " = " + ptext(F) + "."),
        steg("Kontroll", "Derivera svaret: du ska få tillbaka integranden."),
        steg("Svar", ptext(F)),
    ]
    return uppgift("Elementära primitiver", 1, visa_integral(f), f, F, stegs)


def mall_linjar_inre(rng):
    """Nivå 1: f(kx + m), dela med den konstanta inre derivatan k."""
    k = rng.choice([2, 3, 4, 5, -2, -3, Rational(1, 2)])
    m = rng.randint(-4, 4)
    u = k * x + m
    typ = rng.choice(["exp", "cos", "sin", "inv", "pot"])
    c = nz(rng, -4, 4)
    if typ == "exp":
        f, G = c * exp(u), c * exp(u)
        regel = "∫ eᵘ du = eᵘ"
    elif typ == "cos":
        f, G = c * cos(u), c * sin(u)
        regel = "∫ cos u du = sin u"
    elif typ == "sin":
        f, G = c * sin(u), -c * cos(u)
        regel = "∫ sin u du = −cos u"
    elif typ == "inv":
        f, G = c / u, c * log(Abs(u))
        regel = "∫ 1/u du = ln|u|"
    else:
        n = rng.randint(2, 5)
        f, G = c * u ** n, c * u ** (n + 1) / (n + 1)
        regel = "∫ uⁿ du = uⁿ⁺¹/(n + 1)"
    F = G / k
    kontrollera(F, f)
    fel = [(G * k, "Du har multiplicerat med den inre derivatan. Man ska dela med den: "
                   "derivera ditt svar och jämför."),
           (G, "Du har glömt att dela med den inre derivatan " + tal(k) + ".")]
    stegs = [
        steg("Ledtråd", "Den inre funktionen " + poly(u) + " är linjär. Integrera som vanligt och "
                        "dela med den inre derivatan " + tal(k) + "."),
        steg("Formel", regel + ", med u = " + poly(u) + ". Inre derivatan är " + tal(k) + "."),
        steg("Integrera", integral_text(f) + " = " + ptext(F) + "."),
        steg("Kontroll", "Derivera med kedjeregeln: den inre derivatan " + tal(k)
                         + " tar ut divisionen."),
        steg("Svar", ptext(F)),
    ]
    return uppgift("Linjär inre funktion", 1, visa_integral(f), f, F, stegs, fel=fel)


# ---------------------------------------------------------------- nivå 2

def mall_variabelbyte(rng):
    """Nivå 2: inre derivatan finns som faktor, variabelbyte med hakparentes (12.16)."""
    typ = rng.choice(["pot", "pot", "exp", "ln_kvot", "trig_kvot", "lnpot"])
    if typ == "pot":
        n = rng.choice([2, 3])
        mm = rng.randint(2, 5)
        c0 = nz(rng, -5, 5)
        a = n * (mm + 1) * nz(rng, -2, 2) if rng.random() < 0.5 else nz(rng, -6, 6)
        g = x ** n + c0
        f = a * x ** (n - 1) * g ** mm
        F = Rational(a, n * (mm + 1)) * g ** (mm + 1)
        dt = "dt = " + str(n) + "x" + ("" if n == 2 else "²") + " dx"
        hak = "[ t = " + poly(g) + ", " + dt + " ]"
        it = tal(Rational(a, n)) + " ∫ t" + str(mm).translate(SUPMAP) + " dt"
        res = tal(Rational(a, n * (mm + 1))) + "t" + str(mm + 1).translate(SUPMAP)
        fel = [(a * g ** (mm + 1) / (mm + 1), "Glöm inte att dt = " + dt[5:] + ": faktorn "
                + str(n) + " måste kompenseras.")]
    elif typ == "exp":
        b = nz(rng, -3, 3)
        a = 2 * b * nz(rng, -2, 2) if rng.random() < 0.5 else nz(rng, -6, 6)
        f = a * x * exp(b * x ** 2)
        F = Rational(a, 2 * b) * exp(b * x ** 2)
        hak = "[ t = " + poly(b * x ** 2) + ", dt = " + poly(2 * b * x) + " dx ]"
        it = tal(Rational(a, 2 * b)) + " ∫ eᵗ dt"
        res = tal(Rational(a, 2 * b)) + "eᵗ"
        fel = [(a * exp(b * x ** 2) / (2 * b * x),
                "Man kan inte dela med en inre derivata som innehåller x. Byt variabel i stället.")]
    elif typ == "ln_kvot":
        c0 = rng.randint(1, 9)
        a = nz(rng, -6, 6)
        g = x ** 2 + c0
        f = a * x / g
        F = Rational(a, 2) * log(g)
        hak = "[ t = " + poly(g) + ", dt = 2x dx ]"
        it = tal(Rational(a, 2)) + " ∫ 1/t dt"
        res = tal(Rational(a, 2)) + " ln|t|"
        fel = [(a * log(g), "Täljaren är bara halva derivatan av nämnaren: dt = 2x dx.")]
    elif typ == "trig_kvot":
        c0 = rng.randint(2, 6)
        a = nz(rng, -5, 5)
        if rng.random() < 0.5:
            g = c0 + cos(x)
            f = a * sin(x) / g
            F = -a * log(g)
            hak = "[ t = " + str(c0) + " + cos x, dt = −sin x dx ]"
            it = tal(-a) + " ∫ 1/t dt"
            res = tal(-a) + " ln|t|"
            fel = [(a * log(g), "Kontrollera tecknet: dt = −sin x dx.")]
        else:
            g = c0 + sin(x)
            f = a * cos(x) / g
            F = a * log(g)
            hak = "[ t = " + str(c0) + " + sin x, dt = cos x dx ]"
            it = tal(a) + " ∫ 1/t dt"
            res = tal(a) + " ln|t|"
            fel = []
    else:
        n = rng.randint(1, 4)
        a = (n + 1) * nz(rng, -2, 2) if rng.random() < 0.5 else nz(rng, -5, 5)
        f = a * log(x) ** n / x
        F = Rational(a, n + 1) * log(x) ** (n + 1)
        hak = "[ t = ln x, dt = (1/x) dx ]"
        it = tal(a) + " ∫ t" + (str(n).translate(SUPMAP) if n > 1 else "") + " dt"
        res = tal(Rational(a, n + 1)) + "t" + str(n + 1).translate(SUPMAP)
        fel = []
    kontrollera(F, f)
    stegs = [
        steg("Ledtråd", "Finns den inre derivatan som faktor? Välj t som den inre funktionen."),
        steg("Variabelbyte", integral_text(f) + " = " + hak + " = " + it + "."),
        steg("Integrera i t", "= " + res + " + C."),
        steg("Tillbaka till x", "= " + ptext(F) + ". Svaret ska alltid uttryckas i x."),
        steg("Svar", ptext(F)),
    ]
    return uppgift("Variabelbyte", 2, visa_integral(f), f, F, stegs, fel=fel)


def mall_partial_poly(rng):
    """Nivå 2: (ax + b)·e^(kx), sin(kx) eller cos(kx); polynomet deriveras (12.19)."""
    a = nz(rng, -3, 3)
    b = rng.randint(-4, 4)
    k = rng.choice([1, 2, 3, -1, -2])
    g = a * x + b
    typ = rng.choice(["exp", "sin", "cos"])
    if typ == "exp":
        h, Fh = exp(k * x), exp(k * x) / k
    elif typ == "sin":
        h, Fh = sin(k * x), -cos(k * x) / k
    else:
        h, Fh = cos(k * x), sin(k * x) / k
    f = expand(g) * h
    rest = integrate(Fh * a, x)
    F = Fh * g - rest
    kontrollera(F, f)
    fel = [(Fh * g + rest, "Teckenfel: formeln är F·g − ∫ F·g' dx. Sätt parentes kring den "
                           "andra integralen."),
           (integrate(g, x) * h, "Det är polynomet som ska deriveras (g), inte integreras.")]
    stegs = [
        steg("Ledtråd", "Partialintegration: låt polynomet " + poly(g) + " vara g (deriveras bort) "
                        "och " + skriv(h) + " vara f (integreras)."),
        steg("Välj f och g", "f = " + skriv(h) + ", F = " + skriv(Fh) + ";  g = " + poly(g)
             + ", g' = " + tal(a) + "."),
        steg("Formeln", "∫ f·g dx = F·g − ∫ F·g' dx = " + skriv(Fh * g) + " " + MINUS + " "
             + integral_text(Fh * a, par=True) + "."),
        steg("Integrera klart", "∫ " + skriv(Fh * a) + " dx = " + skriv(rest) + ", så svaret blir "
             + ptext(F) + "."),
        steg("Svar", ptext(F)),
    ]
    return uppgift("Partialintegration", 2, visa_integral(f), f, F, stegs, fel=fel)


def mall_partial_ln(rng):
    """Nivå 2: xⁿ ln x eller arctan(ax): skriv 1·ln x och låt ln/arctan deriveras."""
    if rng.random() < 0.65:
        n = rng.choice([0, 1, 1, 2, 3])
        c = nz(rng, -3, 3)
        h = x ** n
        f = c * h * log(x)
        Fh = x ** (n + 1) / (n + 1)
        rest = integrate(c * Fh / x, x)
        F = c * Fh * log(x) - rest
        gtext, gder = "ln x", "1/x"
        h_f = h
        ftext_ = "1" if n == 0 else skriv(h)
        led = ("Skriv ln x som 1 · ln x och låt 1:an integreras." if n == 0 else
               "Låt ln x vara g (deriveras) och " + skriv(h) + " vara f (integreras).")
    else:
        a = rng.choice([1, 2, 3])
        c = nz(rng, -3, 3)
        f = c * atan(a * x)
        Fh = x
        rest = integrate(c * x * a / (1 + a ** 2 * x ** 2), x)
        F = c * x * atan(a * x) - rest
        gtext, gder = skriv(atan(a * x)), skriv(a / (1 + a ** 2 * x ** 2))
        ftext_ = "1"
        h_f = S(1)
        led = "Skriv " + skriv(atan(a * x)) + " som 1 · " + skriv(atan(a * x)) + " och låt 1:an integreras."
    kontrollera(F, f)
    stegs = [
        steg("Ledtråd", led),
        steg("Välj f och g", "f = " + ftext_ + ", F = " + skriv(Fh) + ";  g = " + gtext + ", g' = " + gder + "."),
        steg("Formeln", "∫ f·g dx = F·g − ∫ F·g' dx = " + skriv(c * Fh * (f / c / h_f)) + " " + MINUS
             + " " + integral_text(simplify(c * Fh * diff(f / c / h_f, x)), par=True) + "."),
        steg("Integrera klart", "∫ F·g' dx = " + skriv(rest) + ", så svaret blir " + ptext(F) + "."),
        steg("Svar", ptext(F)),
    ]
    return uppgift("Partialintegration med ln och arctan", 2, visa_integral(f), f, F, stegs)


def _partialbrak_steg(T, N, termer, F, ansats, ekv):
    return [
        steg("Ledtråd", "Täljarens grad är lägre än nämnarens. Faktorisera nämnaren och gör en "
                        "partialbråksuppdelning."),
        steg("Faktorisera", kvadkompl_text(*koeff(N)[1:]) + "."),
        steg("Ansats", ansats + ". Multiplicera med nämnaren och jämför koefficienter: " + ekv + "."),
        steg("Integrera", "Uppdelningen blir " + termer + ", och varje term integreras: "
             + ptext(F) + "."),
        steg("Svar", ptext(F)),
    ]


def mall_partialbrak(rng):
    """Nivå 2: (px + q)/((x − a)(x − b)), ansats A/(x − a) + B/(x − b)."""
    a, b = rng.sample(range(-5, 6), 2)
    A, B = nz(rng, -4, 4), nz(rng, -4, 4)
    T = expand(A * (x - b) + B * (x - a))
    N = expand((x - a) * (x - b))
    if T.free_symbols == set() or Poly_deg(T) != 1:
        raise KontrollFel("täljaren ska vara av grad 1")
    f = T / N
    F = A * log(Abs(x - a)) + B * log(Abs(x - b))
    kontrollera(F, f)
    p, q = koeff(T)
    ansats = skriv(f) + " = A/(" + poly(x - a) + ") + B/(" + poly(x - b) + ")"
    ekv = poly(T) + " = A(" + poly(x - b) + ") + B(" + poly(x - a) + "), koeff. för x: A + B = " + tal(p) \
          + ", koeff. för x⁰: " + lin_text([(-b, "A"), (-a, "B")]) + " = " + tal(q) \
          + ", vilket ger A = " + tal(A) + ", B = " + tal(B)
    termer = skriv(A / (x - a) + B / (x - b))
    stegs = _partialbrak_steg(T, N, termer, F, ansats, ekv)
    fel = [(A * log(Abs(x - b)) + B * log(Abs(x - a)), "A och B har bytt plats. Kontrollera vilken "
                                                       "faktor varje konstant hör till.")]
    return uppgift("Partialbråk", 2, visa_brak_integral(T, N), f, F, stegs, fel=fel)


def plus_text(st):
    """' + st' eller ' − st' beroende på tecknet."""
    return " " + MINUS + " " + st[1:] if st.startswith(MINUS) else " + " + st


def lin_text(par):
    """Linjärkombination som text: [(−4, "A"), (2, "B")] → −4A + 2B."""
    ut = ""
    for c, n in par:
        if c == 0:
            continue
        tk = ("" if abs(c) == 1 else str(abs(c))) + n
        ut += (MINUS + tk if c < 0 else tk) if not ut else ((" " + MINUS + " " if c < 0 else " + ") + tk)
    return ut or "0"


def Poly_deg(p):
    from sympy import degree
    return degree(p, x)


def koeff(p):
    """Koefficienterna i ett polynom i x, högsta graden först."""
    from sympy import Poly
    return [int(c) for c in Poly(expand(p), x).all_coeffs()]


# ---------------------------------------------------------------- nivå 3

def mall_polydiv_dubbel(rng):
    """Nivå 3: polynomdivision först, eller dubbelrot A/(x − a) + B/(x − a)² + C/(x − b)."""
    if rng.random() < 0.5:
        a, b = rng.sample(range(-4, 5), 2)
        A, B = nz(rng, -3, 3), nz(rng, -3, 3)
        k = nz(rng, -2, 2)
        m = rng.randint(-3, 3)
        N = expand((x - a) * (x - b))
        T = expand((k * x + m) * N + A * (x - b) + B * (x - a))
        if Poly_deg(T) != 3:
            raise KontrollFel("grad")
        f = T / N
        q = k * x + m
        F = k * x ** 2 / 2 + m * x + A * log(Abs(x - a)) + B * log(Abs(x - b))
        kontrollera(F, f)
        stegs = [
            steg("Ledtråd", "Täljarens grad är högre än nämnarens: gör polynomdivision först."),
            steg("Polynomdivision", "(" + poly(T) + ")/(" + poly(N) + ") = " + poly(q)
                 + plus_text(skriv(expand(T - q * N) / N)) + "."),
            steg("Faktorisera och dela upp", kvadkompl_text(*koeff(N)[1:])
                 + ". Ansatsen A/(" + poly(x - a) + ") + B/(" + poly(x - b) + ") ger A = " + tal(A)
                 + ", B = " + tal(B) + "."),
            steg("Integrera", "∫ (" + poly(q) + ") dx + ∫ (" + skriv(A / (x - a) + B / (x - b))
                 + ") dx = " + ptext(F) + "."),
            steg("Svar", ptext(F)),
        ]
        fel = [(A * log(Abs(x - a)) + B * log(Abs(x - b)),
                "Du har glömt polynomdelen " + poly(q) + " från polynomdivisionen.")]
        return uppgift("Polynomdivision och partialbråk", 3, visa_brak_integral(T, N), f, F, stegs,
                       fel=fel)
    a, b = rng.sample(range(-4, 5), 2)
    A, B, C = nz(rng, -3, 3), nz(rng, -4, 4), nz(rng, -3, 3)
    N = expand((x - a) ** 2 * (x - b))
    T = expand(A * (x - a) * (x - b) + B * (x - b) + C * (x - a) ** 2)
    if Poly_deg(T) > 2 or T == 0:
        raise KontrollFel("grad")
    f = T / N
    F = A * log(Abs(x - a)) - B / (x - a) + C * log(Abs(x - b))
    kontrollera(F, f)
    stegs = [
        steg("Ledtråd", "Nämnaren är " + skriv((x - a) ** 2) + "·(" + poly(x - b) + "). En dubbelrot "
                        "ger två termer i ansatsen."),
        steg("Ansats", "A/(" + poly(x - a) + ") + B/(" + poly(x - a) + ")² + C/(" + poly(x - b)
             + "). Multiplicera med nämnaren och jämför koefficienter (eller sätt in x = " + tal(a)
             + " och x = " + tal(b) + "): A = " + tal(A) + ", B = " + tal(B) + ", C = " + tal(C) + "."),
        steg("Integrera", "∫ B/(x − a)² dx skrivs som B(x − a)⁻² och ger −B/(x − a), inte ln. "
                          "Alltså: " + ptext(F) + "."),
        steg("Svar", ptext(F)),
    ]
    fel = [(A * log(Abs(x - a)) + B * log(Abs(x - a)) + C * log(Abs(x - b)),
            "(x − a)⁻² ska integreras med potensregeln och ger −1/(x − a), inte ln.")]
    return uppgift("Partialbråk med dubbelrot", 3, visa_brak_integral(T, N), f, F, stegs, fel=fel)


def mall_arctan(rng):
    """Nivå 3: (Bx + C)/((x + p)² + q²): kvadratkomplettera, t = x + p, ln + arctan."""
    p = rng.randint(-3, 3)
    q = rng.choice([1, 1, 2, 2, 3])
    B = rng.choice([0, 1, 2, 2, 4, -2, 6])
    C = rng.randint(-6, 6)
    N = expand((x + p) ** 2 + q ** 2)
    T = B * x + C
    K = C - B * p
    if T == 0 or K == 0 and B == 0:
        raise KontrollFel("noll")
    f = T / N
    F = Rational(B, 2) * log(N) + Rational(K, q) * atan((x + p) / q)
    kontrollera(F, f)
    tt = "t = " + poly(x + p) + ", dt = dx" if p != 0 else "t = x"
    at = ("arctan x" if p == 0 else "arctan(" + poly(x + p) + ")") if q == 1 else \
        "arctan(" + ("x" if p == 0 else "(" + poly(x + p) + ")") + "/" + str(q) + ")"
    svar = ((tal(Rational(B, 2)).replace("1", "", 1) if abs(Rational(B, 2)) == 1 else tal(Rational(B, 2)))
            + " ln(" + poly(N) + ")" if B else "")
    kq = Rational(K, q)
    if kq != 0:
        ktext = ("" if abs(kq) == 1 else tal(abs(kq)) + " ") + at
        svar = (svar + (" " + MINUS + " " if kq < 0 else " + ") + ktext) if svar else \
            ((MINUS if kq < 0 else "") + ktext)
    svar += " + C"
    stegs = [
        steg("Ledtråd", "Nämnaren saknar reella nollställen. Visa det med kvadratkomplettering och "
                        "byt sedan variabel."),
        steg("Kvadratkomplettera", kvadkompl_text(2 * p, p ** 2 + q ** 2) + ", ett positivt tal "
             "plus en kvadrat, alltså inga reella nollställen."),
        steg("Variabelbyte", "[ " + tt + " ] ger täljaren " + poly(B * x - B * p + C).replace("x", "t")
             + " och nämnaren t² + " + str(q ** 2) + ". Dela upp i en t-del och en konstant del."),
        steg("Integrera", ("∫ " + str(B) + "t/(t² + " + str(q ** 2) + ") dt = " + tal(Rational(B, 2))
                           + " ln(t² + " + str(q ** 2) + ");  " if B else "")
             + "∫ " + tal(K) + "/(t² + " + str(q ** 2) + ") dt = " + tal(Rational(K, q))
             + " arctan(t/" + str(q) + ") (faktorn 1/" + str(q) + " kommer från inre derivatan av t/" + str(q) + ")."
             if q != 1 else
             ("∫ " + str(B) + "t/(t² + 1) dt = " + tal(Rational(B, 2)) + " ln(t² + 1);  " if B else "")
             + "∫ " + tal(K) + "/(t² + 1) dt = " + tal(K) + " arctan t."),
        steg("Tillbaka till x", svar + "."),
        steg("Svar", svar),
    ]
    fel = [] if q == 1 else [(Rational(B, 2) * log(N) + Rational(K, q ** 2) * atan((x + p) / q),
                              "Kontrollera faktorn framför arctan: derivera arctan(t/" + str(q) + ").")]
    return uppgift("Andragradsnämnare (arctan)", 3, visa_brak_integral(T, N), f, F, stegs, fel=fel)


def mall_trig_potens(rng):
    """Nivå 3: sin³x, cos³x (spara en faktor) eller sin²kx, cos²kx (dubbla vinkeln)."""
    c = rng.choice([1, 1, 2, 3, 4, 6, -2, -3])
    typ = rng.choice(["sin3", "cos3", "sin2", "cos2"])
    if typ in ("sin3", "cos3"):
        if typ == "sin3":
            f = c * sin(x) ** 3
            F = c * (-cos(x) + cos(x) ** 3 / 3)
            spar = "sin³x = sin²x · sin x = (1 − cos²x) sin x"
            hak = "[ t = cos x, dt = −sin x dx ]"
            it = "−∫ (1 − t²) dt = −t + t³/3"
        else:
            f = c * cos(x) ** 3
            F = c * (sin(x) - sin(x) ** 3 / 3)
            spar = "cos³x = cos²x · cos x = (1 − sin²x) cos x"
            hak = "[ t = sin x, dt = cos x dx ]"
            it = "∫ (1 − t²) dt = t − t³/3"
        stegs = [
            steg("Ledtråd", "Udda potens: spara en faktor till dt och skriv om resten med "
                            "trigonometriska ettan."),
            steg("Skriv om", spar + "."),
            steg("Variabelbyte", hak + ": " + it + " (gånger " + tal(c) + ")."),
            steg("Tillbaka till x", ptext(expand(F)) + "."),
            steg("Svar", ptext(expand(F))),
        ]
        F = expand(F)
    else:
        k = rng.choice([1, 2, 3])
        if typ == "sin2":
            f = c * sin(k * x) ** 2
            F = c * (x / 2 - sin(2 * k * x) / (4 * k))
            form = "sin²u = (1 − cos 2u)/2"
        else:
            f = c * cos(k * x) ** 2
            F = c * (x / 2 + sin(2 * k * x) / (4 * k))
            form = "cos²u = (1 + cos 2u)/2"
        F = expand(F)
        stegs = [
            steg("Ledtråd", "Jämn potens: skriv om med formeln för dubbla vinkeln."),
            steg("Skriv om", form + ", med u = " + skriv(k * x) + "."),
            steg("Integrera", "Integrera term för term, och dela med den inre derivatan "
                              + str(2 * k) + " i cos " + skriv(2 * k * x) + ": " + ptext(F) + "."),
            steg("Svar", ptext(F)),
        ]
    kontrollera(F, f)
    return uppgift("Trigonometriska potenser", 3, visa_integral(f), f, F, stegs)


def mall_rotuttryck(rng):
    """Nivå 3: (bx + c)/√(x + a) med t = √(x + a), x = t² − a, dx = 2t dt."""
    a = rng.randint(2, 6)
    b = nz(rng, -2, 3)
    c = rng.randint(-4, 4)
    f = (b * x + c) / sqrt(x + a)
    # (b(t² − a) + c)/t · 2t dt = 2(b t² − ab + c) dt
    Ft = 2 * (b * t ** 3 / 3 + (c - a * b) * t)
    F = Ft.subs(t, sqrt(x + a))
    kontrollera(F, f)
    stegs = [
        steg("Ledtråd", "Rotuttryck √(x + " + str(a) + "): prova t = √(x + " + str(a) + ")."),
        steg("Variabelbyte", "[ t = √(x + " + str(a) + ") ⇒ x = t² − " + str(a) + ", dx = 2t dt ]."),
        steg("Integranden i t", "(" + poly(b * Symbol("x")).replace("x", "(t² − " + str(a) + ")")
             + (" + " + str(c) if c > 0 else (" " + MINUS + " " + str(-c) if c < 0 else "")) + ")/t · 2t dt = "
             + "(" + skriv(expand(2 * (b * t ** 2 - a * b + c))) + ") dt."),
        steg("Integrera", "= " + skriv(expand(Ft)).replace("x", "t") + " + C."),
        steg("Tillbaka till x", ptext(F) + "."),
        steg("Svar", ptext(F)),
    ]
    fel = [(Ft.subs(t, sqrt(x)), "Vid återgången är t = √(x + " + str(a) + "), inte √x.")]
    return uppgift("Rotuttryck", 3, visa_integral(f), f, F, stegs, fel=fel)


# ---------------------------------------------------------------- register

MALLAR = {
    "elementara": mall_elementara,
    "linjar_inre": mall_linjar_inre,
    "variabelbyte": mall_variabelbyte,
    "partial_poly": mall_partial_poly,
    "partial_ln": mall_partial_ln,
    "partialbrak": mall_partialbrak,
    "polydiv_dubbel": mall_polydiv_dubbel,
    "arctan": mall_arctan,
    "trig_potens": mall_trig_potens,
    "rotuttryck": mall_rotuttryck,
}

NIVAER = {
    1: ["elementara", "linjar_inre"],
    2: ["variabelbyte", "partial_poly", "partial_ln", "partialbrak"],
    3: ["polydiv_dubbel", "arctan", "trig_potens", "rotuttryck"],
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

KONSTANT = re.compile(r"\s*\+\s*(C|C_?1|C₁|D|K)\s*$")


def forbered(text):
    """Ta bort 'F(x) =' och '+ C', och gör om |…| till abs(…). Returnerar (text, hade_C)."""
    s = text.strip()
    s = re.sub(r"^(F\(x\)|∫.*?dx|y)\s*=\s*", "", s, flags=re.I)
    hade_c = bool(KONSTANT.search(s))
    s = KONSTANT.sub("", s)
    s = re.sub(r"ln\s*\|([^|]+)\|", r"ln(abs(\1))", s)
    while "|" in s:
        s2 = re.sub(r"\|([^|]+)\|", r"abs(\1)", s)
        if s2 == s:
            break
        s = s2
    return s, hade_c


def ratta_primitiv(kf, text):
    s, hade_c = forbered(text)
    try:
        elev = K8.tolka(s)
        if elev.free_symbols - {x}:
            raise ValueError
    except Exception:
        if re.search(r"(?<![a-zA-Z])t(?![a-zA-Z])", s):
            return {"status": "fel", "meddelande": "Svaret ska uttryckas i x. Gå tillbaka från t "
                                                   "till x efter variabelbytet."}
        return {"status": "tolkningsfel",
                "meddelande": "Jag kunde inte läsa uttrycket. Skriv * mellan faktorer om det "
                              "behövs, t.ex. x*e^(2x), och |x - 1| eller abs(x - 1) för belopp."}
    f = sympify(kf["integrand"])
    try:
        d = D(elev)
    except Exception:
        return {"status": "tolkningsfel", "meddelande": "Jag kunde inte derivera uttrycket."}
    if K10._samma_funktion(d, f):
        if kf.get("abs") and "ln" in s and "abs" not in s:
            return {"status": "ej_forenklat",
                    "meddelande": "Rätt derivata, men skriv ln|…| med absolutbelopp, så att "
                                  "svaret gäller även där uttrycket är negativt."}
        if not hade_c:
            return {"status": "ratt", "meddelande": "Rätt! Glöm inte + C i redovisningen."}
        return {"status": "ratt", "meddelande": "Rätt!"}
    for u, medd in kf.get("fel", []):
        try:
            if K10._samma_funktion(d, D(sympify(u))):
                return {"status": "fel", "meddelande": medd}
        except Exception:
            pass
    if K10._samma_funktion(-d, f):
        return {"status": "fel", "meddelande": "Nästan: ditt svar deriverat ger integranden med fel "
                                               "tecken."}
    return {"status": "fel", "meddelande": "Inte rätt. Derivera ditt svar och jämför med "
                                           "integranden, eller öppna nästa steg."}


RATTARE = {"primitiv": ratta_primitiv}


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
