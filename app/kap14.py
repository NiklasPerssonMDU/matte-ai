"""Uppgiftsmallar: kapitel 14, Användning av integraler.

Bygger på kursbokens kapitel 14 (sammanfattat i metoder/kap14_anvandning_av_integraler.md):
plan area ("övre minus undre", skärningspunkter, uppdelning där kurvorna byter plats),
volym med skivformeln V = ∫ A(x) dx, rotationsvolym kring x-axeln (∫ π f² dx) och kring
y-axeln med rörformeln (∫ 2πx f dx), samt kurvlängd ∫ √(1 + f'²) dx. Lösningarna ställer
alltid upp elementet (dA, dV, ds) först. Varje mall kontrollerar facit med SymPy.

Pq-formeln används inte: skärningspunkter tas fram med kvadratkomplettering.

Körs både lokalt (python3 kap14.py) och i webbläsaren via Pyodide.
"""

import json
import random

from sympy import (E, Rational, S, Symbol, diff, exp, expand, integrate, log, pi, simplify, sqrt,
                   srepr)

import kap07 as K7
import kap08 as K8
import kap12 as K12
import rationella as R
from rationella import MINUS, KontrollFel, poly, steg, tal, x

KAPITEL = {
    "id": "kap14",
    "namn": "Kapitel 14 – Användning av integraler",
    "prompt": "kap14_anvandning_av_integraler.md",
    "nivaer": {
        "1": "1 – area mellan kurva och x-axeln, rotationsvolym kring x-axeln",
        "2": "2 – area mellan två kurvor, rotation kring y-axeln, skivformeln",
        "3": "3 – kurvor som byter plats, kurvlängd",
    },
}

TIPS = "Svara exakt, t.ex. 32/3, 8pi eller 14/3 + ln(2)."


def skriv(e):
    return K12.skriv(e)


def asc(e):
    return K12.asc(e)


def vtext(v):
    v = S(v)
    return tal(v) if v.is_Rational else skriv(v)


def falt(fid, etikett, v, fel=()):
    return K8.falt_tal(fid, etikett, v, platshallare="t.ex. 32/3 eller 8pi", tips=TIPS, fel=fel)


def uppgift(mall, niva, instruktion, visning_text, uppgift_text, falt_, stegs):
    return K7.uppgift(mall, niva, instruktion, [{"typ": "text", "text": visning_text}], uppgift_text,
                      [falt_], stegs)


def int_text(a, b, f, pre=""):
    st = skriv(f)
    return pre + "∫_{" + vtext(a) + "}^{" + vtext(b) + "} " + ("(" + st + ")" if S(f).is_Add else st) + " dx"


def ins(F, a, b):
    return "[" + skriv(F) + "]_{" + vtext(a) + "}^{" + vtext(b) + "}"


def nz(rng, lo, hi):
    return R.slumpa_nollskilt(rng, lo, hi)


def fel_filter(fel, v):
    return [(u, m) for u, m in fel if simplify(S(u) - v) != 0 and simplify(S(u) + v) != 0 or
            (simplify(S(u) + v) == 0 and simplify(S(u) - v) != 0)]


def rotter_text(d, r1, r2):
    """Lösning av d(x) = 0 (andragrad med heltalsrötter) med kvadratkomplettering."""
    k = R.poly_ledande(d) if hasattr(R, "poly_ledande") else None
    from sympy import Poly
    c = Poly(expand(d), x).all_coeffs()
    lead = c[0]
    monisk = expand(d / lead)
    b, cc = Poly(monisk, x).all_coeffs()[1:]
    txt = poly(d) + " = 0 ⇔ " if lead != 1 else ""
    p = Rational(b, 2)
    rest = p ** 2 - cc
    txt += poly(monisk) + " = 0 ⇔ (" + poly(x + p) + ")² = " + tal(rest) + " ⇔ " + poly(x + p) + " = ±" \
           + tal(sqrt(rest)) + ", alltså x = " + tal(r1) + " och x = " + tal(r2)
    return txt


# ---------------------------------------------------------------- nivå 1

def mall_area_xaxel(rng):
    """Nivå 1: arean mellan en parabel och x-axeln (mellan nollställena)."""
    r1, r2 = sorted(rng.sample(range(-3, 5), 2))
    c = rng.choice([1, 1, 2, 3])
    f = expand(-c * (x - r1) * (x - r2))
    F = integrate(f, x)
    A = simplify(F.subs(x, r2) - F.subs(x, r1))
    stegs = [
        steg("Ledtråd", "Gör en skiss. Kurvan ligger ovanför x-axeln mellan nollställena: ta fram dem "
                        "först."),
        steg("Nollställen", rotter_text(f, r1, r2) + "."),
        steg("Areaelement", "dA = (" + poly(f) + ") dx, eftersom kurvan ligger överst och x-axeln "
                            "(y = 0) underst."),
        steg("Integrera", int_text(r1, r2, f, "A = ") + " = " + ins(F, r1, r2) + " = " + vtext(A) + "."),
        steg("Svar", vtext(A) + " areaenheter"),
    ]
    return uppgift("Area mellan kurva och x-axeln", 1, "Beräkna arean av området.",
                   "Området mellan y = " + poly(f) + " och x-axeln",
                   "Beräkna arean mellan y = " + asc(f) + " och x-axeln.",
                   falt("svar", "Arean", A, fel=[(-A, "Arean kan inte vara negativ: övre minus undre.")]),
                   stegs)


def mall_rot_x(rng):
    """Nivå 1: rotation kring x-axeln, dV = π f(x)² dx."""
    typ = rng.choice(["rot", "rot", "pot", "lin", "inv", "exp"])
    if typ == "rot":
        c = rng.choice([1, 4, 9])
        a, b = 0, rng.choice([1, 2, 3, 4])
        f = sqrt(c * x)
        f2 = c * x
    elif typ == "pot":
        n = rng.choice([1, 2])
        c = rng.choice([1, 2, 3])
        a, b = 0, rng.choice([1, 2, 3])
        f = c * x ** n
        f2 = c ** 2 * x ** (2 * n)
    elif typ == "lin":
        k = rng.choice([1, 2, 3])
        m = rng.randint(1, 3)
        a, b = 0, rng.choice([1, 2, 3])
        f = k * x + m
        f2 = expand(f ** 2)
    elif typ == "inv":
        a, b = 1, rng.choice([2, 3, 4])
        f = 1 / x
        f2 = x ** -2
    else:
        k = rng.choice([1, 2])
        a, b = 0, 1
        f = exp(k * x)
        f2 = exp(2 * k * x)
    F = integrate(pi * f2, x)
    V = simplify(F.subs(x, b) - F.subs(x, a))
    if simplify(integrate(pi * f ** 2, (x, a, b)) - V) != 0:
        raise KontrollFel("volym")
    stegs = [
        steg("Ledtråd", "Varje snitt vinkelrätt mot x-axeln är en cirkelskiva med radien f(x)."),
        steg("Volymelement", "dV = π·f(x)² dx = π·" + skriv(f2) + " dx."),
        steg("Integrera", "V = ∫_{" + vtext(a) + "}^{" + vtext(b) + "} π·" + ("(" + skriv(f2) + ")" if S(f2).is_Add
                                                                             else skriv(f2))
             + " dx = " + ins(F, a, b) + " = " + vtext(V) + "."),
        steg("Svar", vtext(V) + " volymenheter"),
    ]
    fel = [(V / pi, "Glöm inte π i volymelementet dV = π f(x)² dx."),
           (simplify(integrate(2 * pi * f, (x, a, b))), "Radien ska kvadreras: dV = π f(x)² dx.")]
    return uppgift("Rotationsvolym kring x-axeln", 1, "Beräkna volymen.",
                   "y = " + skriv(f) + ",  " + vtext(a) + " ≤ x ≤ " + vtext(b) + ", roterar kring x-axeln",
                   "Området under y = " + asc(f) + ", " + str(a) + " <= x <= " + str(b)
                   + ", roterar kring x-axeln. Beräkna volymen.",
                   falt("svar", "Volymen", V, fel=fel_filter(fel, V)), stegs)


# ---------------------------------------------------------------- nivå 2

def mall_area_tva(rng):
    """Nivå 2: arean mellan två kurvor, skärningspunkter med kvadratkomplettering."""
    r1, r2 = sorted(rng.sample(range(-3, 5), 2))
    b0, c0 = rng.randint(-3, 3), rng.randint(-3, 3)
    g = x ** 2 + b0 * x + c0
    if rng.random() < 0.6:
        f = expand(g - (x - r1) * (x - r2))          # en linje
        d = expand(f - g)
    else:
        f = expand(g - 2 * (x - r1) * (x - r2))      # en nedåtvänd parabel
        d = expand(f - g)
    F = integrate(d, x)
    A = simplify(F.subs(x, r2) - F.subs(x, r1))
    mitt = Rational(r1 + r2, 2)
    stegs = [
        steg("Ledtråd", "Gör en skiss. Ta fram skärningspunkterna genom att sätta uttrycken lika."),
        steg("Skärningspunkter", poly(f) + " = " + poly(g) + " ⇔ " + rotter_text(-d, r1, r2) + "."),
        steg("Vilken ligger överst?", "Prova t.ex. x = " + tal(mitt) + ": y = " + poly(f) + " ger "
             + tal(f.subs(x, mitt)) + " och y = " + poly(g) + " ger " + tal(g.subs(x, mitt))
             + ", så y = " + poly(f) + " ligger överst."),
        steg("Areaelement", "dA = (övre − undre) dx = (" + poly(d) + ") dx."),
        steg("Integrera", int_text(r1, r2, d, "A = ") + " = " + ins(F, r1, r2) + " = " + vtext(A) + "."),
        steg("Svar", vtext(A) + " areaenheter"),
    ]
    return uppgift("Area mellan två kurvor", 2, "Beräkna arean av området mellan kurvorna.",
                   "Området mellan y = " + poly(f) + " och y = " + poly(g),
                   "Beräkna arean mellan y = " + asc(f) + " och y = " + asc(g) + ".",
                   falt("svar", "Arean", A, fel=[(-A, "Negativt: du har tagit undre minus övre.")]),
                   stegs)


def mall_rot_y(rng):
    """Nivå 2: rotation kring y-axeln med rörformeln, dV = 2πx f(x) dx."""
    typ = rng.choice(["parabel", "parabel", "pot", "rot", "exp"])
    if typ == "parabel":
        b = rng.choice([1, 2, 3, 4])
        c = rng.choice([1, 2])
        a = 0
        f = expand(c * x * (b - x))
    elif typ == "pot":
        n = rng.choice([1, 2, 3])
        a, b = 0, rng.choice([1, 2, 3])
        f = rng.choice([1, 2, 3]) * x ** n
    elif typ == "rot":
        a, b = 0, rng.choice([1, 4, 9])
        f = rng.choice([1, 2, 3]) * sqrt(x)
    else:
        a, b = 0, 1
        f = exp(x ** 2)
    integrand = expand(2 * pi * x * f)
    F = integrate(integrand, x)
    V = simplify(F.subs(x, b) - F.subs(x, a))
    stegs = [
        steg("Ledtråd", "Området roterar kring y-axeln: dela upp det i tunna rör (rörformeln)."),
        steg("Volymelement", "Ett rör på avståndet x från y-axeln har höjden f(x) och tjockleken dx: "
                             "dV = 2πx·f(x) dx = 2πx·" + K12.skriv(f) if not S(f).is_Add else
             "Ett rör på avståndet x från y-axeln har höjden f(x) och tjockleken dx: dV = 2πx·f(x) dx = "
             "2πx·(" + poly(f) + ") dx."),
        steg("Integrera", "V = ∫_{" + vtext(a) + "}^{" + vtext(b) + "} " + ("(" + skriv(integrand) + ")"
                                                                          if integrand.is_Add else skriv(integrand)) + " dx = "
             + ins(F, a, b) + " = " + vtext(V) + "."),
        steg("Svar", vtext(V) + " volymenheter"),
    ]
    if not S(f).is_Add:
        stegs[1]["text"] += " dx."
    fel = [(simplify(integrate(pi * f ** 2, (x, a, b))), "Det där är volymen vid rotation kring x-axeln. "
                                                          "Kring y-axeln: dV = 2πx f(x) dx."),
           (simplify(integrate(2 * pi * f, (x, a, b))), "Glöm inte faktorn x (rörets radie) i 2πx f(x).")]
    return uppgift("Rotationsvolym kring y-axeln", 2, "Beräkna volymen.",
                   "Området mellan y = " + skriv(f) + " och x-axeln, " + vtext(a) + " ≤ x ≤ " + vtext(b)
                   + ", roterar kring y-axeln",
                   "Området under y = " + asc(f) + ", " + str(a) + " <= x <= " + str(b)
                   + ", roterar kring y-axeln. Beräkna volymen.",
                   falt("svar", "Volymen", V, fel=fel_filter(fel, V)), stegs)


FORMER = {
    "kvadrat": ("en kvadrat med sidan", lambda s: s ** 2, "s²"),
    "halvcirkel": ("en halvcirkel med diametern", lambda s: pi * s ** 2 / 8, "π(s/2)²/2 = πs²/8"),
    "triangel": ("en likbent rätvinklig triangel med kateten", lambda s: s ** 2 / 2, "s²/2"),
}


def mall_skiva(rng):
    """Nivå 2: skivformeln V = ∫ A(x) dx med känd tvärsnittsarea."""
    form = rng.choice(list(FORMER))
    namn, area, atxt = FORMER[form]
    typ = rng.choice(["lin", "rot", "parabel"])
    if typ == "lin":
        k = rng.choice([1, 2, 3])
        a, b = 0, rng.choice([1, 2, 3])
        s = k * x
    elif typ == "rot":
        a, b = 0, rng.choice([1, 4, 9])
        s = sqrt(x)
    else:
        b = rng.choice([1, 2])
        a = -b
        s = b ** 2 - x ** 2
    A = expand(area(s))
    F = integrate(A, x)
    V = simplify(F.subs(x, b) - F.subs(x, a))
    stegs = [
        steg("Ledtråd", "Skivformeln: V = ∫ A(x) dx, där A(x) är tvärsnittsarean vid x."),
        steg("Tvärsnittsarea", "Med s = " + skriv(s) + " är arean " + atxt + ", alltså A(x) = " + skriv(A) + "."),
        steg("Integrera", "V = ∫_{" + vtext(a) + "}^{" + vtext(b) + "} " + ("(" + skriv(A) + ")" if A.is_Add
                                                                          else skriv(A)) + " dx = "
             + ins(F, a, b) + " = " + vtext(V) + "."),
        steg("Svar", vtext(V) + " volymenheter"),
    ]
    fel = [(simplify(integrate(s, (x, a, b))), "Integrera tvärsnittsarean A(x), inte sidan.")]
    return uppgift("Volym med skivformeln", 2, "Beräkna kroppens volym.",
                   "Kroppen ligger mellan x = " + vtext(a) + " och x = " + vtext(b) + ". Snittet vid x är "
                   + namn + " " + skriv(s) + ".",
                   "En kropp ligger mellan x = " + str(a) + " och x = " + str(b) + ". Varje tvärsnitt "
                   "vinkelrätt mot x-axeln är " + namn + " " + asc(s) + ". Beräkna volymen.",
                   falt("svar", "Volymen", V, fel=fel_filter(fel, V)), stegs)


# ---------------------------------------------------------------- nivå 3

def mall_area_byter(rng):
    """Nivå 3: kurvorna byter plats i intervallet; dela upp vid skärningspunkten."""
    if rng.random() < 0.6:
        r1, r2 = sorted(rng.sample(range(-3, 4), 2))
        b0, c0 = rng.randint(-2, 2), rng.randint(-2, 2)
        f = expand(x ** 2 + b0 * x + c0)
        g = expand(f - (x - r1) * (x - r2))
        k = rng.choice([1, 2])
        if rng.random() < 0.5:
            a, b, punkter = r1, r2 + k, [r1, r2, r2 + k]
        else:
            a, b, punkter = r1 - k, r2, [r1 - k, r1, r2]
        txt = poly(f) + " = " + poly(g) + " ⇔ " + rotter_text(expand((x - r1) * (x - r2)), r1, r2)
    else:
        c = rng.choice([1, 2])
        f, g = x ** 3, c ** 2 * x
        a, b = -c, c
        if rng.random() < 0.5:
            a, b = 0, c + 1
            punkter = [0, c, c + 1]
        else:
            punkter = [-c, 0, c]
        txt = "x³ = " + ("" if c == 1 else str(c ** 2)) + "x ⇔ x(x − " + str(c) + ")(x + " + str(c) + ") = 0, alltså x = 0 och x = ±" + str(c)
    delar = []
    A = S(0)
    for p, q in zip(punkter, punkter[1:]):
        m = Rational(p + q, 2)
        over, under = (f, g) if f.subs(x, m) > g.subs(x, m) else (g, f)
        d = expand(over - under)
        v = integrate(d, (x, p, q))
        delar.append((p, q, d, v))
        A += v
    I = integrate(f - g, (x, a, b))
    if simplify(abs(I) - A) == 0:
        raise KontrollFel("ingen uppdelning behövs")
    stegs = [
        steg("Ledtråd", "Gör en skiss. Kurvorna skär varandra inne i intervallet, så de byter plats: "
                        "dela upp integralen."),
        steg("Skärningspunkter", txt + "."),
        steg("Dela upp", "  ".join("Mellan " + tal(p) + " och " + tal(q) + ": dA = (" + poly(d) + ") dx, "
                                    + int_text(p, q, d) + " = " + vtext(v) + "." for p, q, d, v in delar)),
        steg("Summa", "A = " + " + ".join(vtext(v) for *_, v in delar) + " = " + vtext(A) + "."),
        steg("Svar", vtext(A) + " areaenheter"),
    ]
    fel = [(abs(I), "Kurvorna byter plats i intervallet. Dela upp vid skärningspunkten och ta övre "
                    "minus undre i varje del.")]
    return uppgift("Kurvor som byter plats", 3, "Beräkna arean av området mellan kurvorna.",
                   "Området mellan y = " + skriv(f) + " och y = " + poly(g) + " för " + tal(a) + " ≤ x ≤ " + tal(b),
                   "Beräkna arean mellan y = " + asc(f) + " och y = " + asc(g) + " för " + str(a) + " <= x <= "
                   + str(b) + ".",
                   falt("svar", "Arean", A, fel=fel_filter(fel, A)), stegs)


def mall_kurvlangd(rng):
    """Nivå 3: kurvlängd L = ∫ √(1 + f'(x)²) dx med snäll integrand."""
    typ = rng.choice(["pot32", "pot32", "ln", "kub"])
    if typ == "pot32":
        c = rng.choice([0, 0, 1, 2, 3])
        kv = [q * q - 1 - c for q in range(1, 7) if q * q - 1 - c >= 0]
        a, b = sorted(rng.sample(kv, 2))
        f = Rational(2, 3) * (x + c) ** Rational(3, 2)
        fp = sqrt(x + c)
        inner = 1 + c + x
        rot = sqrt(inner)
        F = Rational(2, 3) * inner ** Rational(3, 2)
        roten = skriv(rot)
    elif typ == "ln":
        a, b = 1, rng.choice([2, 3, 4, E])
        f = x ** 2 / 8 - log(x)
        fp = x / 4 - 1 / x
        inner = expand(1 + fp ** 2)
        rot = x / 4 + 1 / x
        F = x ** 2 / 8 + log(x)
        roten = "x/4 + 1/x (en jämn kvadrat: 1 + f'² = (x/4 + 1/x)²)"
    else:
        a, b = 1, rng.choice([2, 3])
        f = x ** 3 / 6 + 1 / (2 * x)
        fp = x ** 2 / 2 - 1 / (2 * x ** 2)
        inner = expand(1 + fp ** 2)
        rot = x ** 2 / 2 + 1 / (2 * x ** 2)
        F = x ** 3 / 6 - 1 / (2 * x)
        roten = "x²/2 + 1/(2x²) (en jämn kvadrat)"
    L = simplify(F.subs(x, b) - F.subs(x, a))
    if simplify(diff(f, x) - fp) != 0 or simplify(rot ** 2 - inner) != 0:
        raise KontrollFel("kurvlängd")
    stegs = [
        steg("Ledtråd", "Bågelementet är ds = √(1 + f'(x)²) dx. Derivera först och förenkla 1 + f'(x)²."),
        steg("Derivera", "f'(x) = " + skriv(fp) + "."),
        steg("Förenkla", "1 + f'(x)² = " + skriv(inner) + ", så √(1 + f'(x)²) = " + roten + "."),
        steg("Integrera", "L = ∫_{" + vtext(a) + "}^{" + vtext(b) + "} " + ("(" + skriv(rot) + ")" if rot.is_Add
                                                                          else skriv(rot)) + " dx = "
             + ins(F, a, b) + " = " + vtext(L) + "."),
        steg("Svar", vtext(L) + " längdenheter"),
    ]
    return uppgift("Kurvlängd", 3, "Beräkna kurvans längd.",
                   "y = " + skriv(f) + ",  " + vtext(a) + " ≤ x ≤ " + vtext(b),
                   "Beräkna längden av kurvan y = " + asc(f) + " för " + asc(a) + " <= x <= " + asc(b) + ".",
                   falt("svar", "Längden", L), stegs)


# ---------------------------------------------------------------- register

MALLAR = {
    "area_xaxel": mall_area_xaxel,
    "rot_x": mall_rot_x,
    "area_tva": mall_area_tva,
    "rot_y": mall_rot_y,
    "skiva": mall_skiva,
    "area_byter": mall_area_byter,
    "kurvlangd": mall_kurvlangd,
}

NIVAER = {
    1: ["area_xaxel", "rot_x"],
    2: ["area_tva", "rot_y", "skiva"],
    3: ["area_byter", "kurvlangd"],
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


RATTARE = {"exakt": K8.ratta_exakt}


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
        text = text.split(" a.e.")[0].split(" v.e.")[0]
        for enhet in ("areaenheter", "volymenheter", "längdenheter", "ae", "ve", "le"):
            if text.endswith(" " + enhet):
                text = text[: -len(enhet) - 1]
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
        print("  facit:", u["facit"]["svar"]["varde"])
