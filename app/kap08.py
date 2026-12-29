"""Uppgiftsmallar: kapitel 8, Elementära funktioner.

Bygger på kursbokens kapitel 8 (sammanfattat i metoder/kap08_elementara_funktioner.md):
logaritmer och logaritmlagar, exponential- och logaritmekvationer, radianer, exakta
trigonometriska värden med standardtrianglarna, trigonometriska ekvationer,
arcusfunktioner och hjälpvinkelmetoden. Varje mall skriver lösningen med bokens metod
och notation (t.ex. ²log 8, k2π) och kontrollerar facit med SymPy.

Andragradsekvationer löses med kvadratkomplettering, som i resten av kursen.

Körs både lokalt (python3 kap08.py) och i webbläsaren via Pyodide.
"""

import json
import random
import re

from sympy import (E, Abs, Rational, S, Symbol, Wild, acos, asin, atan, cos, diff,
                   expand, expand_log, expand_trig, log, nsimplify, pi, simplify, sin,
                   sqrt, srepr, sympify, tan)
from sympy.parsing.sympy_parser import parse_expr

import kap07 as K7
import rationella as R
from rationella import MINUS, KontrollFel, poly, steg, tal, x

k_sym = Symbol("k")

KAPITEL = {
    "id": "kap08",
    "namn": "Kapitel 8 – Elementära funktioner",
    "prompt": "kap08_elementara_funktioner.md",
    "nivaer": {
        "1": "1 – logaritmvärden, radianer, exakta trigvärden, arcus",
        "2": "2 – logaritmlagar, exponentialekvationer, trigonometriska ekvationer",
        "3": "3 – logaritmekvationer, substitution, hjälpvinkelmetoden",
    },
}

SUPS = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


# ---------------------------------------------------------------- formatering

def sup(n):
    return str(n).translate(SUPS)


def logt(a, arg):
    """Bokens skrivsätt: ²log 8, lg 1000, ln 5. arg är redan text."""
    if a == 10:
        return "lg " + arg
    if a == E:
        return "ln " + arg
    return sup(a) + "log " + arg


def tal_arg(v):
    """Ett logaritmargument som text, med parentes för bråk."""
    v = Rational(v)
    return tal(v) if v.is_integer else "(" + tal(v) + ")"


def pi_text(r):
    """r·π som text: π, −π/4, 3π/4, 0."""
    r = Rational(r)
    if r == 0:
        return "0"
    p, q = abs(r.p), r.q
    t = ("" if p == 1 else str(p)) + "π" + ("" if q == 1 else "/" + str(q))
    return (MINUS if r < 0 else "") + t


EXAKT = {S(0): "0", S(1): "1", S.Half: "1/2", sqrt(2) / 2: "1/√2", sqrt(3) / 2: "√3/2",
         sqrt(3): "√3", sqrt(3) / 3: "1/√3"}


def exakt_text(v):
    v = nsimplify(v)
    for varde, t in EXAKT.items():
        if simplify(v - varde) == 0:
            return t
        if simplify(v + varde) == 0:
            return MINUS + t
    raise KontrollFel("oväntat värde " + str(v))


def steg_k(d):
    """Periodtext: k2π, kπ, kπ/2, k2π/3."""
    d = Rational(d)
    t = pi_text(d)
    return "k" + t


def familj_text(a, d, var="x"):
    a, d = Rational(a), Rational(d)
    if a == 0:
        return var + " = " + steg_k(d)
    return var + " = " + pi_text(a) + " + " + steg_k(d)


def kvadratkomplettera_los(b, c, var="x"):
    """Lös var² + b·var + c = 0 med kvadratkomplettering. Returnerar (text, rötter)."""
    h = Rational(b, 2)
    d2 = h ** 2 - c
    if d2 < 0:
        raise KontrollFel("inga reella rötter")
    d = sqrt(d2)
    if not d.is_rational:
        raise KontrollFel("rötterna är inte rationella")
    v = var
    kv = "(" + (v if h == 0 else v + (" + " if h > 0 else " " + MINUS + " ") + tal(abs(h))) + ")²"
    ekv = poly(x ** 2 + b * x + c).replace("x", v) + " = 0"
    delar = [ekv]
    rest = c - h ** 2
    delar.append(kv + (" + " + tal(rest) if rest > 0 else (" " + MINUS + " " + tal(-rest)
                                                          if rest < 0 else "")) + " = 0")
    delar.append(kv + " = " + tal(d2))
    if d == 0:
        rotter = [-h]
        delar.append(v + " = " + tal(-h))
    else:
        rotter = [-h + d, -h - d]
        bas = v if h == 0 else v + (" + " if h > 0 else " " + MINUS + " ") + tal(abs(h))
        delar.append(bas + " = ±" + tal(d))
        delar.append(v + " = " + tal(rotter[0]) + " eller " + v + " = " + tal(rotter[1]))
    return " ⇔ ".join(delar), rotter


def visa_text(t):
    return {"typ": "text", "text": t}


def visa_pot(bas, exp):
    return {"typ": "pot", "bas": bas, "exp": exp}


# ------------------------------------------------------------------- fälttyper

TIPS_TAL = "Svara exakt. Skriv pi för π, sqrt(3) för √3, ln(5) för ln 5."
TIPS_ROTTER = ("Skriv lösningen, t.ex. x = 2 eller x = (ln(5) - 1)/3. Flera lösningar "
               "skiljs med komma. Svara exakt, utan avrundade decimaltal.")
TIPS_FAMILJ = ("Skriv alla lösningar med k som heltal, t.ex. x = pi/4 + k*2pi, "
               "x = -pi/4 + k*2pi. Skriv pi för π.")


def falt_tal(fid, etikett, v, platshallare="t.ex. 3/2 eller sqrt(3)/2", tips=TIPS_TAL,
             fel=()):
    return ({"id": fid, "etikett": etikett, "typ": "text", "platshallare": platshallare,
             "tips": tips},
            {"typ": "exakt", "varde": srepr(S(v)), "fel": [[srepr(S(u)), m] for u, m in fel]})


def falt_rotter(fid, etikett, rotter, falska=(), falsk_medd=""):
    return ({"id": fid, "etikett": etikett, "typ": "text", "platshallare": "t.ex. x = 2",
             "tips": TIPS_ROTTER},
            {"typ": "rotter", "rotter": [srepr(S(r)) for r in rotter],
             "falska": [srepr(S(r)) for r in falska], "falsk_medd": falsk_medd})


def falt_familj(fid, etikett, familjer):
    return ({"id": fid, "etikett": etikett, "typ": "text",
             "platshallare": "t.ex. x = pi/4 + k*2pi, x = -pi/4 + k*2pi", "tips": TIPS_FAMILJ},
            {"typ": "familj", "familjer": [[str(a), str(d)] for a, d in familjer]})


# ---------------------------------------------------------------- logaritmer

# Baser skrivna som potenser av ett primtal c: (a, c, n) med a = c^n.
LOGBASER = [(2, 2, 1), (3, 3, 1), (5, 5, 1), (4, 2, 2), (8, 2, 3), (9, 3, 2), (16, 2, 4),
            (25, 5, 2), (27, 3, 3), (10, 10, 1)]


def mall_logvarde(rng):
    """Nivå 1: ᵃlog b där b är en potens av a (även bråkexponent), lg och ln."""
    typ = rng.choice(["bas", "bas", "bas", "ln"])
    if typ == "ln":
        m = R.slumpa_nollskilt(rng, -5, 6)
        uttr = "ln e" + sup(m)
        varde = Rational(m)
        stegs = [
            steg("Ledtråd", "ln är logaritmen med basen e. Vilket tal ska e upphöjas med för "
                 "att få e" + sup(m) + "?"),
            steg("Räkna", "ln och e tar ut varandra: ln e" + sup(m) + " = " + tal(m) + "."),
            steg("Svar", uttr + " = " + tal(m)),
        ]
        return K7.uppgift("Logaritmvärde", 1, "Beräkna exakt.", [visa_text(uttr)],
                          "Beräkna " + uttr + " exakt.", [falt_tal("v", uttr, varde)], stegs)
    a, c, n = rng.choice(LOGBASER)
    m = rng.randint(-3, 6)
    if c == 10:
        m = rng.randint(-3, 4)
    b = Rational(c) ** m
    varde = Rational(m, n)
    if b == a or b == 1 and rng.random() < 0.7:
        raise KontrollFel("för enkel")
    uttr = logt(a, tal_arg(b))
    if simplify(log(b, a) - varde) != 0:
        raise KontrollFel("logaritmvärdet stämmer inte")
    if n == 1:
        skriv = (tal_arg(b) + " = " + str(c) + sup(m)) if m not in (0, 1) else (
            "1 = " + str(c) + "⁰" if m == 0 else "")
        rakning = logt(a, str(a) + sup(m)) + " = " + tal(m)
    else:
        skriv = (tal_arg(b) + " = " + str(c) + sup(m) + " = (" + str(c) + sup(n) + ")^("
                 + tal(varde) + ") = " + str(a) + "^(" + tal(varde) + ")")
        rakning = logt(a, str(a) + "^(" + tal(varde) + ")") + " = " + tal(varde)
    stegs = [
        steg("Ledtråd", "Vilket tal ska " + str(a) + " upphöjas med för att få " + tal(b)
             + "? Skriv " + tal(b) + " som en potens av " + str(a) + "."),
        steg("Skriv som potens", (skriv + ".") if skriv else "Talet är redan en potens."),
        steg("Logaritmen och potensen tar ut varandra", rakning + "."),
        steg("Svar", uttr + " = " + tal(varde)),
    ]
    return K7.uppgift("Logaritmvärde", 1, "Beräkna exakt.", [visa_text(uttr)],
                      "Beräkna " + uttr + " exakt.", [falt_tal("v", uttr, varde)], stegs)


SMATAL = [2, 3, 4, 5, 6, 10, 12, 15, 18, 20, 24, 30, 36, 40, 48, 50]


def mall_loglagar(rng):
    """Nivå 2: förenkla med logaritmlagarna (8.6)–(8.8) till ett heltal."""
    a = rng.choice([2, 2, 3, 5, 10])
    kk = rng.randint(1, 4)
    if rng.random() < 0.6:
        p, r = rng.choice(SMATAL), rng.choice(SMATAL)
        q = Rational(a ** kk * r, p)
        if not q.is_integer or q < 2 or q > 300 or p == r or q in (p, r):
            raise KontrollFel("otrevliga tal")
        q = int(q)
        uttr = logt(a, str(p)) + " + " + logt(a, str(q)) + " " + MINUS + " " + logt(a, str(r))
        sym = log(p, a) + log(q, a) - log(r, a)
        stegs = [
            steg("Ledtråd", "Slå ihop till en enda logaritm med räknelagarna: summa ger "
                 "produkt (8.6), differens ger kvot (8.7)."),
            steg("Slå ihop", uttr + " = " + logt(a, "(" + str(p) + "·" + str(q) + "/" + str(r)
                                                  + ")") + " = " + logt(a, str(a ** kk)) + "."),
            steg("Skriv som potens", str(a ** kk) + " = " + str(a) + sup(kk) + ", så "
                 + logt(a, str(a) + sup(kk)) + " = " + str(kk) + "."),
            steg("Svar", uttr + " = " + str(kk)),
        ]
    else:
        p = rng.choice([4, 6, 10, 12, 15, 18, 20, 30, 50])
        r = Rational(p ** 2, a ** kk)
        if not r.is_integer or r < 2 or r == p:
            raise KontrollFel("otrevliga tal")
        r = int(r)
        uttr = "2·" + logt(a, str(p)) + " " + MINUS + " " + logt(a, str(r))
        sym = 2 * log(p, a) - log(r, a)
        stegs = [
            steg("Ledtråd", "Flytta in faktorn 2 som en exponent med (8.8), och slå sedan ihop "
                 "med (8.7)."),
            steg("Räknelag (8.8)", "2·" + logt(a, str(p)) + " = " + logt(a, str(p) + "²") + " = "
                 + logt(a, str(p ** 2)) + "."),
            steg("Räknelag (8.7)", logt(a, str(p ** 2)) + " " + MINUS + " " + logt(a, str(r))
                 + " = " + logt(a, "(" + str(p ** 2) + "/" + str(r) + ")") + " = "
                 + logt(a, str(a ** kk)) + "."),
            steg("Skriv som potens", str(a ** kk) + " = " + str(a) + sup(kk) + ", så svaret är "
                 + str(kk) + "."),
            steg("Svar", uttr + " = " + str(kk)),
        ]
    if simplify(expand_log(sym, force=True) - kk) != 0 and abs(float(sym) - kk) > 1e-12:
        raise KontrollFel("logaritmlagarna ger inte svaret")
    return K7.uppgift("Logaritmlagar", 2, "Förenkla så långt som möjligt.", [visa_text(uttr)],
                      "Förenkla " + uttr + ".", [falt_tal("v", "Värde", kk,
                                                         platshallare="t.ex. 3")], stegs)


def mall_expekv(rng):
    """Nivå 2: e^(ax + b) = c (eller med en konstant att flytta), lös med ln."""
    a = rng.choice([1, 2, 3, -1, 2, 4])
    b = rng.randint(-4, 4)
    c = rng.choice([2, 3, 5, 6, 7, 10])
    d = rng.choice([0, 0, rng.randint(1, 6)])
    expo = poly(a * x + b)
    rot = (log(c) - b) / a
    if d:
        hl = c + d
        ekv_text = "e^(" + expo + ") + " + str(d) + " = " + str(hl)
        visning = [visa_pot("e", expo), visa_text("+ " + str(d) + " = " + str(hl))]
    else:
        ekv_text = "e^(" + expo + ") = " + str(c)
        visning = [visa_pot("e", expo), visa_text("= " + str(c))]
    if simplify(E ** (a * rot + b) - c) != 0:
        raise KontrollFel("roten stämmer inte")
    # lös ut x ur ax + b = ln c
    if a == 1:
        losx = ("x = ln " + str(c) + ("" if b == 0 else (" " + MINUS + " " + tal(b) if b > 0
                                                         else " + " + tal(-b))))
    else:
        tl = "ln " + str(c) + ("" if b == 0 else (" " + MINUS + " " + tal(b) if b > 0
                                                  else " + " + tal(-b)))
        losx = "x = (" + tl + ")/" + (tal(a) if a > 0 else "(" + tal(a) + ")")
    stegs = [steg("Ledtråd", "ln är inversen till eˣ. Få exponentialuttrycket ensamt i ena "
                  "ledet och logaritmera sedan båda leden.")]
    kedja = [ekv_text]
    if d:
        kedja.append("e^(" + expo + ") = " + str(c))
        stegs.append(steg("Ensamt i ena ledet", "Subtrahera " + str(d) + " från båda leden: "
                          + " ⇔ ".join(kedja) + "."))
    stegs.append(steg("Logaritmera", "e^(" + expo + ") = " + str(c) + " ⇔ ln e^(" + expo
                      + ") = ln " + str(c) + " ⇔ " + expo + " = ln " + str(c) + "."))
    stegs.append(steg("Lös ut x", expo + " = ln " + str(c) + " ⇔ " + losx + "."))
    stegs.append(steg("Svar", losx))
    return K7.uppgift("Exponentialekvation", 2, "Lös ekvationen exakt.", visning,
                      "Lös ekvationen " + ekv_text + " exakt.",
                      [falt_rotter("x", "Lösning", [rot])], stegs)


def mall_logekv(rng):
    """Nivå 3: ln(x + a) + ln(x + b) = ln c. Logaritmlag, kvadratkomplettering och
    kontroll mot villkoren (en falsk rot)."""
    a = rng.randint(-4, 5)
    b = rng.randint(-4, 5)
    if a == b:
        raise KontrollFel("lika")
    gr = max(-a, -b)                         # villkor: x > gr
    r1 = gr + rng.randint(1, 5)
    r2 = -(a + b) - r1
    c = (r1 + a) * (r1 + b)
    if c <= 0 or r2 > gr or r2 == r1:
        raise KontrollFel("ingen falsk rot")
    xa = poly(x + a)
    xb = poly(x + b)
    ekv = "ln(" + xa + ") + ln(" + xb + ") = ln " + str(c)
    prod = expand((x + a) * (x + b))
    pol = expand(prod - c)
    B, C = pol.coeff(x, 1), pol.coeff(x, 0)
    text, rotter = kvadratkomplettera_los(B, C)
    if sorted(rotter) != sorted([r1, r2]):
        raise KontrollFel("rötterna stämmer inte")
    villk = "x > " + tal(gr)
    falsk_arg = r2 + a if r2 + a <= 0 else r2 + b
    stegs = [
        steg("Ledtråd", "För vilka x är logaritmerna definierade? Slå sedan ihop vänsterledet "
             "till en logaritm."),
        steg("Villkor", "Logaritmer är bara definierade för positiva tal: " + xa + " > 0 och "
             + xb + " > 0, alltså " + villk + "."),
        steg("Räknelag (8.6)", ekv + " ⇔ ln((" + xa + ")(" + xb + ")) = ln " + str(c)
             + " ⇔ (" + xa + ")(" + xb + ") = " + str(c) + " (ln är injektiv)."),
        steg("Andragradsekvation", "(" + xa + ")(" + xb + ") = " + str(c) + " ⇔ " + poly(prod)
             + " = " + str(c) + " ⇔ " + text + "."),
        steg("Pröva rötterna", "x = " + tal(r1) + " uppfyller " + villk + ". x = " + tal(r2)
             + " gör inte det: argumentet blir " + tal(falsk_arg)
             + ", och logaritmen saknar mening. x = " + tal(r2) + " är en falsk rot."),
        steg("Svar", "x = " + tal(r1)),
    ]
    return K7.uppgift("Logaritmekvation", 3, "Lös ekvationen.", [visa_text(ekv)],
                      "Lös ekvationen " + ekv + ".",
                      [falt_rotter("x", "Lösning", [r1], falska=[r2],
                                   falsk_medd="x = " + tal(r2) + " är en falsk rot: sätt in den "
                                   "i ursprungsekvationen. Är alla logaritmer definierade?")],
                      stegs)


def mall_expsubst(rng):
    """Nivå 3: a^(2x) − (p + q)·a^x + pq = 0 med t = a^x."""
    a = rng.choice([2, 2, 3, 5])
    kk = rng.randint(1, 3) if a != 5 else rng.randint(1, 2)
    p = a ** kk
    q = -rng.randint(1, 6)
    B, C = -(p + q), p * q
    a2 = a * a
    text, rotter = kvadratkomplettera_los(B, C, var="t")
    if sorted(rotter) != sorted([p, q]):
        raise KontrollFel("rötterna stämmer inte")

    def term(koef, kropp):
        if koef == 0:
            return ""
        s = " + " if koef > 0 else " " + MINUS + " "
        if abs(koef) == 1 and kropp:
            return s + kropp
        return s + str(abs(koef)) + ("·" if kropp[:1].isdigit() else "") + kropp

    ekv = str(a2) + "ˣ" + term(B, str(a) + "ˣ") + term(C, "") + " = 0"
    ekv_t = "t²" + term(B, "t") + term(C, "") + " = 0"
    stegs = [
        steg("Ledtråd", str(a2) + "ˣ = (" + str(a) + "²)ˣ = (" + str(a) + "ˣ)². Sätt t = "
             + str(a) + "ˣ så blir det en andragradsekvation i t."),
        steg("Substitution", "Med t = " + str(a) + "ˣ: " + ekv + " ⇔ " + ekv_t + "."),
        steg("Lös i t", text + "."),
        steg("Tillbaka till x", str(a) + "ˣ = " + str(p) + " eller " + str(a) + "ˣ = " + tal(q)
             + ". Ekvationen " + str(a) + "ˣ = " + tal(q) + " saknar lösning eftersom "
             + str(a) + "ˣ > 0. " + str(a) + "ˣ = " + str(p) + " = " + str(a) + sup(kk)
             + " ⇔ x = " + str(kk) + "."),
        steg("Svar", "x = " + str(kk)),
    ]
    return K7.uppgift("Exponentialekvation, substitution", 3, "Lös ekvationen.",
                      [visa_text(ekv)], "Lös ekvationen " + ekv + ".",
                      [falt_rotter("x", "Lösning", [kk])], stegs)


# -------------------------------------------------------------- trigonometri

REFVINKLAR = [Rational(1, 6), Rational(1, 4), Rational(1, 3)]   # gånger π


def mall_radianer(rng):
    """Nivå 1: grader till radianer eller tvärtom."""
    q = rng.choice([2, 3, 4, 6, 12])
    p = R.slumpa_nollskilt(rng, -2 * q, 2 * q)
    r = Rational(p, q)
    grad = r * 180
    if rng.random() < 0.5:
        uttr = tal(grad) + "°"
        stegs = [
            steg("Ledtråd", "π rad = 180°. Hur stor del av 180° är vinkeln?"),
            steg("Räkna", tal(grad) + "° = " + tal(grad) + "/180 · π = " + pi_text(r) + "."),
            steg("Svar", uttr + " = " + pi_text(r) + " rad"),
        ]
        return K7.uppgift("Radianer", 1, "Skriv vinkeln i radianer.", [visa_text(uttr)],
                          "Skriv " + uttr + " i radianer.",
                          [falt_tal("v", "Radianer", r * pi, platshallare="t.ex. 3pi/4")], stegs)
    uttr = pi_text(r)
    stegs = [
        steg("Ledtråd", "π rad = 180°. Ersätt π med 180°."),
        steg("Räkna", pi_text(r) + " = " + tal(r) + " · 180° = " + tal(grad) + "°."),
        steg("Svar", uttr + " = " + tal(grad) + "°"),
    ]
    return K7.uppgift("Radianer", 1, "Skriv vinkeln i grader.", [visa_text(uttr + " rad")],
                      "Skriv " + uttr + " rad i grader.",
                      [falt_tal("v", "Grader", grad, platshallare="t.ex. 135",
                                tips="Skriv bara talet, utan °.")], stegs)


def _kvadrant(v0):
    """v0 i [0, 2) (gånger π). Returnerar (kvadranttext, referensvinkel, cos-tecken, sin-tecken)."""
    if v0 < Rational(1, 2):
        return "första kvadranten", v0, 1, 1
    if v0 < 1:
        return "andra kvadranten", 1 - v0, -1, 1
    if v0 < Rational(3, 2):
        return "tredje kvadranten", v0 - 1, -1, -1
    return "fjärde kvadranten", 2 - v0, 1, -1


FUNK = {"cos": cos, "sin": sin, "tan": tan}


def mall_trigvarde(rng):
    """Nivå 1: exakt värde av cos, sin eller tan för en vinkel i enhetscirkeln."""
    ref = rng.choice(REFVINKLAR)
    kvad = rng.randint(0, 3)
    v0 = [ref, 1 - ref, 1 + ref, 2 - ref][kvad]
    varv = rng.choice([0, 0, 0, 1, -1])
    v = v0 + 2 * varv
    if rng.random() < 0.3:
        v = v - 2                               # negativ vinkel
    fn = rng.choice(["cos", "sin", "tan"])
    varde = FUNK[fn](v * pi)
    kvtext, refv, cs, ss = _kvadrant(v0)
    stegs = [steg("Ledtråd", "Rita vinkeln i enhetscirkeln. cos är x-koordinaten, sin är "
                  "y-koordinaten och tan = sin/cos. Använd standardtrianglarna.")]
    if v != v0:
        n = (v0 - v) / 2
        stegs.append(steg("Samma punkt", pi_text(v) + (" + " if n > 0 else " " + MINUS + " ")
                          + (str(abs(n)) if abs(n) != 1 else "") + "2π = " + pi_text(v0)
                          + ". Ett helt antal varv ger samma punkt på enhetscirkeln."))
    ref_c, ref_s = cos(refv * pi), sin(refv * pi)
    stegs.append(steg("Standardtriangel", pi_text(v0) + " ligger i " + kvtext
                      + ". Vinkeln mot x-axeln är " + pi_text(refv) + ", så punkten är ("
                      + exakt_text(cs * ref_c) + ", " + exakt_text(ss * ref_s) + ")."))
    if fn == "cos":
        rakna = "cos " + pi_text(v) + " = x-koordinaten = " + exakt_text(varde)
    elif fn == "sin":
        rakna = "sin " + pi_text(v) + " = y-koordinaten = " + exakt_text(varde)
    else:
        rakna = ("tan " + pi_text(v) + " = sin/cos = (" + exakt_text(ss * ref_s) + ")/("
                 + exakt_text(cs * ref_c) + ") = " + exakt_text(varde))
    stegs.append(steg("Avläs", rakna + "."))
    uttr = fn + " " + pi_text(v) if v >= 0 else fn + "(" + pi_text(v) + ")"
    stegs.append(steg("Svar", uttr + " = " + exakt_text(varde)))
    fel = []
    andra = {"cos": sin, "sin": cos, "tan": None}[fn]
    if andra is not None and simplify(andra(v * pi) - varde) != 0:
        fel.append((andra(v * pi), "Det där är " + ("sin" if fn == "cos" else "cos")
                    + "-värdet. cos är x-koordinaten och sin är y-koordinaten."))
    if simplify(varde) != 0:
        fel.append((-varde, "Fel tecken. I vilken kvadrant ligger vinkeln, och är "
                    + {"cos": "x", "sin": "y", "tan": "sin/cos"}[fn]
                    + " positiv eller negativ där?"))
    return K7.uppgift("Exakt trigonometriskt värde", 1, "Beräkna exakt.", [visa_text(uttr)],
                      "Beräkna " + uttr + " exakt.",
                      [falt_tal("v", uttr, varde, platshallare="t.ex. sqrt(3)/2 eller -1/sqrt(2)",
                                fel=fel)], stegs)


CVARDEN = {
    "cos": [S.Half, -S.Half, sqrt(2) / 2, -sqrt(2) / 2, sqrt(3) / 2, -sqrt(3) / 2, S(0), S(1),
            S(-1)],
    "sin": [S.Half, -S.Half, sqrt(2) / 2, -sqrt(2) / 2, sqrt(3) / 2, -sqrt(3) / 2, S(0), S(1),
            S(-1)],
    "tan": [S(1), S(-1), sqrt(3), -sqrt(3), sqrt(3) / 3, -sqrt(3) / 3, S(0)],
}


def _grundlosning(fn, c):
    """Lösningsfamiljer (a, d) i enheter av π för fn(u) = c, plus förklaringstext."""
    if fn == "cos":
        v = acos(c) / pi
        if v in (0, 1):
            return [(v, 2)], ("Enda punkten på enhetscirkeln med x-koordinat " + exakt_text(c)
                              + " ges av vinkeln " + pi_text(v) + ".")
        return [(v, 2), (-v, 2)], ("x-koordinaten " + exakt_text(c) + " ger vinkeln " + pi_text(v)
                                   + " (standardtriangel). Spegling i x-axeln ger även "
                                   + pi_text(-v) + " (dvs. ±" + pi_text(v) + ").")
    if fn == "sin":
        v = asin(c) / pi
        if c in (1, -1):
            return [(v, 2)], ("Enda punkten med y-koordinat " + exakt_text(c) + " ges av vinkeln "
                              + pi_text(v) + ".")
        if c == 0:
            return [(0, 1)], ("y-koordinaten är 0 för vinklarna 0 och π, alltså för varje helt "
                              "antal halvvarv.")
        w = 1 - v
        return [(v, 2), (w, 2)], ("y-koordinaten " + exakt_text(c) + " ger vinkeln " + pi_text(v)
                                  + " (standardtriangel). Spegling i y-axeln ger även π "
                                  + (MINUS + " " + pi_text(v) if v >= 0 else "+ " + pi_text(-v))
                                  + " = " + pi_text(w) + ".")
    v = atan(c) / pi
    return [(v, 1)], ("tan u = " + exakt_text(c) + " för u = " + pi_text(v) + ", och tangens "
                      "upprepar sig med perioden π.")


def _normalisera(fam):
    """Familjer (a, d) med a i [0, d) och sorterade, för att kunna jämföra."""
    ut = set()
    for a, d in fam:
        a, d = Rational(a), Rational(d)
        ut.add((a - d * ((a / d).floor()), d))
    return sorted(ut)


def familj_varden(fam, lo=-4, hi=4):
    """Alla lösningar (i enheter av π) i [lo, hi]."""
    v = set()
    for a, d in fam:
        a, d = Rational(a), Rational(d)
        kmin = ((lo - a) / d).floor() - 1
        kmax = ((hi - a) / d).ceiling() + 1
        for kk in range(int(kmin), int(kmax) + 1):
            t = a + d * kk
            if lo <= t <= hi:
                v.add(t)
    return v


def mall_trigekv(rng):
    """Nivå 2: cos x = c, sin x = c eller tan x = c (alla lösningar)."""
    fn = rng.choice(["cos", "sin", "sin", "cos", "tan"])
    c = rng.choice(CVARDEN[fn])
    if c in (0, 1, -1) and rng.random() < 0.6:
        raise KontrollFel("specialfall, ibland")
    fam, forkl = _grundlosning(fn, c)
    for a, d in fam:
        if simplify(FUNK[fn](Rational(a) * pi) - c) != 0:
            raise KontrollFel("grundlösningen stämmer inte")
    ekv = fn + " x = " + exakt_text(c)
    period = "2π" if fn != "tan" else "π"
    alla = " eller ".join(familj_text(a, d) for a, d in fam) + ", k ∈ ℤ"
    stegs = [
        steg("Ledtråd", "Rita enhetscirkeln. " + {"cos": "cos är x-koordinaten.",
                                                  "sin": "sin är y-koordinaten.",
                                                  "tan": "tan = sin/cos."}[fn]
             + " Hitta först lösningarna under ett varv."),
        steg("Lösningar under ett varv", forkl),
        steg("Alla lösningar", "Lägg till ett helt antal " + ("varv, k·2π" if period == "2π"
                                                               else "halvvarv, k·π")
             + ": " + alla + "."),
        steg("Svar", alla),
    ]
    return K7.uppgift("Trigonometrisk ekvation", 2, "Lös ekvationen (ange alla lösningar).",
                      [visa_text(ekv)], "Lös ekvationen " + ekv + " (alla lösningar).",
                      [falt_familj("x", "Alla lösningar", fam)], stegs)


def mall_trigekv_inre(rng):
    """Nivå 3: sin nx = c, cos nx = c eller cos(x − w) = c, sin(x + w) = c."""
    fn = rng.choice(["cos", "sin"])
    c = rng.choice([v for v in CVARDEN[fn] if v not in (0, 1, -1)])
    fam_u, forkl = _grundlosning(fn, c)
    if rng.random() < 0.5:
        n = rng.choice([2, 3])
        inre = str(n) + "x"
        fam = [(Rational(a) / n, Rational(d) / n) for a, d in fam_u]
        ekv = fn + " " + inre + " = " + exakt_text(c)
        tillbaka = ("Ledvis division med " + str(n) + ": " + " eller ".join(familj_text(a, d)
                                                              for a, d in fam) + ".")
        u_alla = " eller ".join(familj_text(a, d, var=inre) for a, d in fam_u)
        inre_sym = n * x
    else:
        w = rng.choice([Rational(1, 6), Rational(1, 4), Rational(1, 3), -Rational(1, 6),
                        -Rational(1, 4), -Rational(1, 3)])
        inre = "x " + ("+ " + pi_text(w) if w > 0 else MINUS + " " + pi_text(-w))
        fam = [(Rational(a) - w, Rational(d)) for a, d in fam_u]
        ekv = fn + "(" + inre + ") = " + exakt_text(c)
        tillbaka = (("Subtrahera " if w > 0 else "Addera ") + pi_text(abs(w))
                    + " i båda leden: " + " eller ".join(familj_text(a, d)
                                                       for a, d in _normalisera_text(fam))
                    + ". (Startvärdet får flyttas ett helt antal perioder.)")
        u_alla = " eller ".join(familj_text(a, d, var="(" + inre + ")") for a, d in fam_u)
        inre_sym = x + w * pi
    # Kontroll: varje lösning i ett fönster uppfyller ekvationen.
    uttr_sym = {"cos": cos, "sin": sin}[fn]
    for t in sorted(familj_varden(fam, -2, 2)):
        if simplify(uttr_sym(inre_sym.subs(x, t * pi)) - c) != 0:
            raise KontrollFel("lösningen stämmer inte")
    fam = _normalisera_text(fam)
    alla = " eller ".join(familj_text(a, d) for a, d in fam) + ", k ∈ ℤ"
    stegs = [
        steg("Ledtråd", "Sätt u = " + inre + " och lös " + fn + " u = " + exakt_text(c)
             + " först. Lös sedan ut x."),
        steg("Lös för u", forkl + " Alltså " + u_alla + "."),
        steg("Lös ut x", tillbaka),
        steg("Svar", alla),
    ]
    return K7.uppgift("Trigonometrisk ekvation, inre funktion", 3,
                      "Lös ekvationen (ange alla lösningar).", [visa_text(ekv)],
                      "Lös ekvationen " + ekv + " (alla lösningar).",
                      [falt_familj("x", "Alla lösningar", fam)], stegs)


def _normalisera_text(fam):
    """Lägg varje familjs startvärde i ]−d, d] så att texten blir enkel."""
    ut = []
    for a, d in fam:
        a, d = Rational(a), Rational(d)
        while a > d:
            a -= d
        while a <= -d:
            a += d
        ut.append((a, d))
    return ut


def _lin_text(A, c, konst_forst=False):
    """A·x + c·π som text, t.ex. 3x − π eller 3π/2 − 3x."""
    A, c = int(A), Rational(c)
    xt = ("" if abs(A) == 1 else str(abs(A))) + "x"
    if c == 0:
        return (MINUS if A < 0 else "") + xt
    if konst_forst:
        return pi_text(c) + (" " + MINUS + " " if A < 0 else " + ") + xt
    return (MINUS if A < 0 else "") + xt + (" + " + pi_text(c) if c > 0
                                            else " " + MINUS + " " + pi_text(-c))


def _fn_text(fn, A, c, konst_forst=False):
    t = _lin_text(A, c, konst_forst)
    return fn + (" " + t if c == 0 and A > 0 else "(" + t + ")")


def _k_term(d, tecken):
    """+ k2π eller − k2π/3 (d i enheter av π, d > 0)."""
    return (" + " if tecken > 0 else " " + MINUS + " ") + steg_k(d)


def _hl_text(c, d, tecken):
    if c == 0:
        return (MINUS if tecken < 0 else "") + steg_k(d)
    return pi_text(c) + _k_term(d, tecken)


def _los_fall(L, Rfall):
    """Lös L = Rfall + k2π, där L och Rfall är (A, c). Returnerar (text, (a, d))."""
    A1, c1 = L
    B, e = Rfall
    vl = _lin_text(A1, c1, konst_forst=(A1 < 0))
    hl0 = _lin_text(B, e, konst_forst=(B < 0))
    text = vl + " = " + hl0 + " + k2π"
    koef = A1 - B
    if koef == 0:
        raise KontrollFel("fallet ger ingen x-term")
    if koef > 0:
        C, tecken = e - c1, 1
    else:
        koef, C, tecken = -koef, c1 - e, -1
    text += " ⇔ " + _lin_text(koef, 0) + " = " + _hl_text(C, 2, tecken)
    a, d = Rational(C, koef), Rational(2, koef)
    if koef != 1:
        text += " ⇔ x = " + _hl_text(a, d, tecken)
    return text, (a, d)


def mall_trig_lika(rng):
    """Nivå 3: sin a = sin b, cos a = cos b eller sin a = cos b (bokens s. 152–153)."""
    typ = rng.choice(["sin", "sin", "cos", "cos", "blandad", "blandad"])
    m = rng.randint(2, 5)
    n = rng.randint(1, 4)
    if m == n or (typ != "blandad" and m < n):
        raise KontrollFel("välj nya koefficienter")
    p = rng.choice([0, 0, 0, -1, Rational(1, 2), -Rational(1, 2), Rational(1, 3),
                    -Rational(1, 3), Rational(1, 6), -Rational(1, 6), Rational(1, 4)])
    L, R = (m, Rational(p)), (n, S(0))
    if typ == "blandad":
        vfn, hfn = "sin", "cos"
    else:
        vfn = hfn = typ
    ekv = _fn_text(vfn, *L) + " = " + _fn_text(hfn, *R)
    stegs = []
    if typ == "blandad":
        L2 = (-m, Rational(1, 2) - L[1])
        stegs.append(steg("Ledtråd", "Leden har olika funktioner. Skriv om vänsterledet till en "
                          "cosinusfunktion med sin v = cos(π/2 " + MINUS + " v), så att båda leden "
                          "har samma funktion."))
        stegs.append(steg("Skriv om", ekv + " ⇔ cos(π/2 " + MINUS + " ("
                          + _lin_text(*L) + ")) = " + _fn_text(hfn, *R) + " ⇔ "
                          + _fn_text("cos", *L2, konst_forst=True) + " = " + _fn_text(hfn, *R)))
        L, fn = L2, "cos"
    else:
        fn = typ
        regel = ("cos a = cos b ⇔ a = ±b + k2π" if fn == "cos"
                 else "sin a = sin b ⇔ a = b + k2π eller a = π " + MINUS + " b + k2π")
        stegs.append(steg("Ledtråd", "Båda leden har samma funktion. Rita enhetscirkeln och "
                          "använd " + regel + "."))
    A2, c2 = R
    if fn == "cos":
        fall = [(A2, c2), (-A2, -c2)]
        fall_namn = "cos a = cos b ⇔ a = ±b + k2π ger två fall"
    else:
        fall = [(A2, c2), (-A2, 1 - c2)]
        fall_namn = "sin a = sin b ⇔ a = b + k2π eller a = π " + MINUS + " b + k2π ger två fall"
    texter, fam = [], []
    for rf in fall:
        t, f = _los_fall(L, rf)
        texter.append(t)
        fam.append(f)
    v1, v2 = familj_varden([fam[0]]), familj_varden([fam[1]])
    if v1 <= v2 or v2 <= v1:
        raise KontrollFel("ena lösningsfamiljen ingår i den andra")
    stegs.append(steg("Två fall", fall_namn + ". Lös vart och ett för x (k ∈ ℤ)."))
    stegs.append(steg("Fall 1", texter[0]))
    stegs.append(steg("Fall 2", texter[1]))
    # Kontroll: varje lösning i ett fönster uppfyller den ursprungliga ekvationen.
    F = {"sin": sin, "cos": cos}
    vs = F[vfn](m * x + p * pi) - F[hfn](n * x)
    for t in sorted(familj_varden(fam, -2, 2)):
        v = vs.subs(x, t * pi)
        if simplify(v) != 0 and abs(v.evalf(50)) > 1e-40:
            raise KontrollFel("lösningen stämmer inte")
    fam = _normalisera_text(fam)
    alla = " eller ".join(familj_text(a, d) for a, d in fam) + ", k ∈ ℤ"
    stegs.append(steg("Svar", alla + ". (Eftersom k genomlöper alla heltal kan − k skrivas + k.)"
                      if any("− k" in t or MINUS + " k" in t for t in texter) else alla))
    return K7.uppgift("Trigonometrisk ekvation, samma funktion i båda leden", 3,
                      "Lös ekvationen (ange alla lösningar).", [visa_text(ekv)],
                      "Lös ekvationen " + ekv + " (alla lösningar).",
                      [_med_tips(falt_familj("x", "Alla lösningar", fam),
                                 "Har du med båda fallen (a = b + k2π och det andra)?")], stegs)


def _med_tips(falt, tips):
    beskr, facit = falt
    return beskr, dict(facit, saknas_tips=tips)


ARCUS = {"arccos": (acos, "[0,π]", "cosinusvärde"), "arcsin": (asin, "[−π/2,π/2]", "sinusvärde"),
         "arctan": (atan, "]−π/2,π/2[", "tangensvärde")}


def mall_arcus(rng):
    """Nivå 1: arccos, arcsin, arctan av standardvärden."""
    fn = rng.choice(["arccos", "arcsin", "arctan"])
    c = rng.choice(CVARDEN["tan" if fn == "arctan" else "cos"])
    f, intervall, ordet = ARCUS[fn]
    v = f(c) / pi
    uttr = fn + "(" + exakt_text(c) + ")" if c < 0 else fn + " " + exakt_text(c)
    stegs = [
        steg("Ledtråd", fn + " " + "x är den vinkel i intervallet " + intervall + " vars "
             + ordet + " är x."),
        steg("Sök vinkeln", "Vilken vinkel i " + intervall + " har " + ordet + "t "
             + exakt_text(c) + "? Enhetscirkeln och standardtrianglarna ger " + pi_text(v) + "."),
        steg("Kontroll", {"arccos": "cos", "arcsin": "sin", "arctan": "tan"}[fn] + " "
             + pi_text(v) + " = " + exakt_text(c) + ", och " + pi_text(v) + " ligger i "
             + intervall + "."),
        steg("Svar", uttr + " = " + pi_text(v)),
    ]
    fel = [(-v * pi, "Kontrollera tecknet: vilken vinkel i " + intervall + " har rätt "
            + ordet + "?")] if v != 0 and fn == "arccos" else []
    return K7.uppgift("Arcusfunktion", 1, "Beräkna exakt.", [visa_text(uttr)],
                      "Beräkna " + uttr + " exakt.",
                      [falt_tal("v", uttr, v * pi, platshallare="t.ex. 3pi/4", fel=fel)], stegs)


def mall_arcus_sammansatt(rng):
    """Nivå 2: arcsin(sin v) eller arccos(cos v) där v ligger utanför intervallet."""
    fn = rng.choice(["arcsin", "arccos"])
    ref = rng.choice(REFVINKLAR)
    if fn == "arcsin":
        v = rng.choice([1 - ref, 1 + ref, 2 - ref, -1 + ref, ref + 2])
        inre_v = sin(v * pi)
        inre_f = "sin"
    else:
        v = rng.choice([-ref, 1 + ref, 2 - ref, 2 + ref, -1 + ref])
        inre_v = cos(v * pi)
        inre_f = "cos"
    f, intervall, ordet = ARCUS[fn]
    svar = f(inre_v) / pi
    if svar == v:
        raise KontrollFel("v ligger redan i intervallet")
    uttr = fn + "(" + inre_f + " " + (pi_text(v) if v > 0 else "(" + pi_text(v) + ")") + ")"
    stegs = [
        steg("Ledtråd", "Beräkna det inre värdet först. Tänk på att " + fn + " alltid ger en "
             "vinkel i " + intervall + ", så svaret är inte alltid " + pi_text(v) + "."),
        steg("Inre värdet", inre_f + " " + pi_text(v) + " = " + exakt_text(inre_v) + "."),
        steg("Yttre funktionen", fn + " " + exakt_text(inre_v) + " är den vinkel i " + intervall
             + " vars " + ordet + " är " + exakt_text(inre_v) + ": " + pi_text(svar) + "."),
        steg("Svar", uttr + " = " + pi_text(svar)),
    ]
    fel = [(v * pi, "Nej: " + pi_text(v) + " ligger inte i " + intervall + ". " + fn + " ger "
            "alltid en vinkel i det intervallet.")]
    return K7.uppgift("Arcus av trigonometrisk funktion", 2, "Beräkna exakt.",
                      [visa_text(uttr)], "Beräkna " + uttr + " exakt.",
                      [falt_tal("v", uttr, svar * pi, platshallare="t.ex. pi/3", fel=fel)], stegs)


# (a, b, R, φ/π) med a sin x + b cos x = R sin(x + φ)
HJALP = [(sqrt(3), 1, 2, Rational(1, 6)), (1, sqrt(3), 2, Rational(1, 3)),
         (1, 1, sqrt(2), Rational(1, 4)), (1, -1, sqrt(2), -Rational(1, 4)),
         (sqrt(3), -1, 2, -Rational(1, 6)), (-1, sqrt(3), 2, Rational(2, 3)),
         (1, -sqrt(3), 2, -Rational(1, 3)), (-1, 1, sqrt(2), Rational(3, 4))]


def _koef_text(v, forst):
    """Koefficient framför sin/cos: '√3 ', '−', '2√3 ', ' + ', ' − 2 '."""
    v = nsimplify(v)
    neg = v < 0
    a = abs(v)
    if a == 1:
        kropp = ""
    elif a == sqrt(3):
        kropp = "√3 "
    elif a == sqrt(2):
        kropp = "√2 "
    elif (a / sqrt(3)).is_integer:
        kropp = str(a / sqrt(3)) + "√3 "
    elif (a / sqrt(2)).is_integer:
        kropp = str(a / sqrt(2)) + "√2 "
    else:
        kropp = str(a) + " "
    if forst:
        return (MINUS if neg else "") + kropp
    return (" " + MINUS + " " if neg else " + ") + kropp


def _tal_rot(v):
    """Tal med rötter som text: √3, −1, 2√3, √2."""
    v = nsimplify(v)
    neg = MINUS if v < 0 else ""
    a = abs(v)
    for r, rt in ((sqrt(3), "√3"), (sqrt(2), "√2")):
        q = a / r
        if q.is_Integer:
            return neg + ("" if q == 1 else str(q)) + rt
    return neg + str(a)


def _r_text(r):
    r = nsimplify(r)
    if r == sqrt(2):
        return "√2"
    if (r / sqrt(2)).is_integer and not r.is_integer:
        return str(r / sqrt(2)) + "√2"
    return str(r)


def mall_hjalpvinkel(rng):
    """Nivå 3: skriv a sin x + b cos x som R sin(x + φ)."""
    a, b, Rr, fi = rng.choice(HJALP)
    m = rng.choice([1, 1, 2, 3])
    a, b, Rr = a * m, b * m, Rr * m
    uttr = _koef_text(a, True) + "sin x" + _koef_text(b, False) + "cos x"
    facit = Rr * sin(x + fi * pi)
    if simplify(expand_trig(facit) - (a * sin(x) + b * cos(x))) != 0:
        raise KontrollFel("hjälpvinkeln stämmer inte")
    c1, s1 = cos(fi * pi), sin(fi * pi)
    rtxt = _r_text(Rr)
    fi_txt = pi_text(fi)
    inre = "x + " + fi_txt if fi > 0 else "x " + MINUS + " " + pi_text(-fi)
    svar_txt = (rtxt if rtxt != "1" else "") + " sin(" + inre + ")"
    a2 = (_tal_rot(a) if a > 0 and "√" not in _tal_rot(a) else "(" + _tal_rot(a) + ")") + "²"
    b2 = (_tal_rot(b) if b > 0 and "√" not in _tal_rot(b) else "(" + _tal_rot(b) + ")") + "²"
    summa = nsimplify(a ** 2 + b ** 2)
    amp = "√" + str(summa) + ("" if "√" + str(summa) == rtxt else " = " + rtxt)
    stegs = [
        steg("Ledtråd", "Bryt ut √(a² + b²), där a och b är koefficienterna framför sin x och "
             "cos x. Sök sedan en vinkel φ så att du kan använda additionsformeln för sinus."),
        steg("Amplituden", "√(" + a2 + " + " + b2 + ") = " + amp + "."),
        steg("Bryt ut", uttr + " = " + rtxt + "(" + exakt_text(a / Rr) + "·sin x"
             + (" + " if b > 0 else " " + MINUS + " ") + exakt_text(abs(b) / Rr) + "·cos x)."),
        steg("Hitta φ", "Vi söker φ med cos φ = " + exakt_text(c1) + " och sin φ = "
             + exakt_text(s1) + ". Enhetscirkeln ger φ = " + fi_txt + "."),
        steg("Additionsformeln", rtxt + "(cos φ·sin x + sin φ·cos x) = " + rtxt + " sin(x + φ) = "
             + svar_txt.strip() + "."),
        steg("Svar", uttr + " = " + svar_txt.strip()),
    ]
    return K7.uppgift("Hjälpvinkelmetoden", 3, "Skriv som en enda sinusfunktion R·sin(x + φ).",
                      [visa_text(uttr)], "Skriv " + uttr + " som en enda sinusfunktion.",
                      [({"id": "f", "etikett": "R·sin(x + φ)", "typ": "text",
                         "platshallare": "t.ex. 2sin(x + pi/6)",
                         "tips": "Skriv pi för π och sqrt(2) för √2."},
                        {"typ": "hjalpvinkel", "uttryck": srepr(facit)})], stegs)


MALLAR = {
    "logvarde": mall_logvarde,
    "radianer": mall_radianer,
    "trigvarde": mall_trigvarde,
    "arcus": mall_arcus,
    "loglagar": mall_loglagar,
    "expekv": mall_expekv,
    "trigekv": mall_trigekv,
    "arcus_sammansatt": mall_arcus_sammansatt,
    "logekv": mall_logekv,
    "expsubst": mall_expsubst,
    "trigekv_inre": mall_trigekv_inre,
    "trig_lika": mall_trig_lika,
    "hjalpvinkel": mall_hjalpvinkel,
}

NIVAER = {
    1: ["logvarde", "radianer", "trigvarde", "arcus"],
    2: ["loglagar", "expekv", "trigekv", "arcus_sammansatt"],
    3: ["logekv", "expsubst", "trigekv_inre", "trig_lika", "hjalpvinkel"],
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

def _lg(v):
    return log(v, 10)


LOKALT = {"x": x, "k": k_sym, "pi": pi, "e": E, "E": E, "sqrt": sqrt, "ln": log, "lg": _lg,
          "log": log, "sin": sin, "cos": cos, "tan": tan, "arcsin": asin, "arccos": acos,
          "arctan": atan}


def _logbas(t):
    """log_2(8), log2 8, log_10 x -> (log(8)/log(2)) osv."""
    while True:
        m = re.search(r"(?<![a-z])log_?\s*(\d+)\s*", t)
        if not m:
            return t
        bas, rest = m.group(1), t[m.end():]
        if rest.startswith("("):
            djup = 0
            for i, ch in enumerate(rest):
                djup += ch == "("
                djup -= ch == ")"
                if djup == 0:
                    break
            arg, efter = rest[1:i], rest[i + 1:]
        else:
            m2 = re.match(r"[\w.]+(/[\w.]+)?", rest)
            if not m2:
                raise ValueError("logaritm utan argument")
            arg, efter = m2.group(0), rest[m2.end():]
        t = t[:m.start()] + "(log(" + arg + ")/log(" + bas + "))" + efter


def tolka(text, evaluate=True):
    t = text.strip()
    t = re.sub(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)log\s*(?=[\w(.])", lambda m: "log_" + m.group(1).translate(
        str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")) + " ", t)
    t = _logbas(t)
    t = (t.replace(MINUS, "-").replace("·", "*").replace("²", "^2").replace("³", "^3")
         .replace("π", "pi").replace("X", "x").strip())
    t = re.sub(r"(\d),(\d)", r"\1.\2", t)
    t = re.sub(r"√\s*\(", "sqrt(", t)
    t = re.sub(r"√\s*(\d+|[a-z])", r"sqrt(\1)", t)
    t = re.sub(r"(?<![a-z])k\s*(\d)", r"k*\1", t)
    t = re.sub(r"(?<![a-z])k\s*pi", "k*pi", t)
    t = re.sub(r"\bn\b", "k", t)
    # 2xsin(x), xln(x), )cos(x): multiplikationstecken före en funktion
    t = re.sub(r"([x\d)])(?=(sin|cos|tan|ln|lg|log|sqrt|arcsin|arccos|arctan)\s*\()", r"\1*", t)
    t = t.replace("°", "")
    if not t:
        raise ValueError("tomt")
    lok = dict(LOKALT)
    u = parse_expr(t, local_dict=lok, transformations=R._TRANSF, evaluate=evaluate)
    if u.free_symbols - {x, k_sym}:
        raise ValueError("okänd variabel")
    return u


def _lika(a, b):
    d = a - b
    try:
        if simplify(d) == 0 or simplify(expand_log(d, force=True)) == 0:
            return True
    except Exception:
        pass
    try:
        return abs(complex(d.evalf(30))) < 1e-20
    except Exception:
        return False


def ratta_exakt(kf, text):
    if R.UNGEFAR in text:
        return {"status": "tolkningsfel", "meddelande": "Svaret ska vara exakt, utan ≈."}
    try:
        elev = tolka(text)
        if elev.free_symbols:
            raise ValueError
    except Exception:
        return {"status": "tolkningsfel",
                "meddelande": "Jag kunde inte läsa svaret. Skriv t.ex. 3/2, sqrt(3)/2, "
                              "-1/sqrt(2) eller 3pi/4."}
    facit = sympify(kf["varde"])
    if _lika(elev, facit):
        if R.DECIMAL.search(text) and not Rational(str(facit)).is_integer if facit.is_Rational \
                else R.DECIMAL.search(text):
            return {"status": "ej_forenklat",
                    "meddelande": "Rätt värde, men skriv det exakt (bråk, rötter, π) i stället "
                                  "för som decimaltal."}
        return {"status": "ratt", "meddelande": "Rätt!"}
    for u, medd in kf.get("fel", []):
        if _lika(elev, sympify(u)):
            return {"status": "fel", "meddelande": medd}
    return {"status": "fel",
            "meddelande": "Inte rätt. Öppna nästa steg om du vill ha hjälp."
                          + (R.EXAKT_TIPS if R.DECIMAL.search(text) else "")}


def _dela(text):
    t = re.sub(r"\bx\s*=", " ", text)
    return [d.strip() for d in re.split(r"\beller\b|;|,(?!\d)|\boch\b", t) if d.strip()]


def ratta_rotter(kf, text):
    if R.UNGEFAR in text:
        return {"status": "tolkningsfel", "meddelande": "Svaret ska vara exakt, utan ≈."}
    try:
        elev = [tolka(d) for d in _dela(text)]
        if not elev or any(e.free_symbols for e in elev):
            raise ValueError
    except Exception:
        return {"status": "tolkningsfel",
                "meddelande": "Jag kunde inte läsa svaret. Skriv t.ex. x = 2 eller "
                              "x = (ln(5) - 1)/3."}
    facit = [sympify(r) for r in kf["rotter"]]
    falska = [sympify(r) for r in kf.get("falska", [])]
    har = [any(_lika(e, f) for e in elev) for f in facit]
    extra = [e for e in elev if not any(_lika(e, f) for f in facit)]
    if all(har) and not extra:
        if R.DECIMAL.search(text):
            return {"status": "ej_forenklat",
                    "meddelande": "Rätt värde, men skriv det exakt, t.ex. med ln, i stället för "
                                  "som decimaltal."}
        return {"status": "ratt", "meddelande": "Rätt!"}
    if any(any(_lika(e, f) for f in falska) for e in extra):
        return {"status": "fel", "meddelande": kf["falsk_medd"]}
    if extra:
        return {"status": "fel",
                "meddelande": "Minst ett av dina värden är inte en lösning. Sätt in det i "
                              "ekvationen och kontrollera." + (R.EXAKT_TIPS if
                                                              R.DECIMAL.search(text) else "")}
    return {"status": "fel", "meddelande": "Det saknas en lösning."}


def tolka_familjer(text):
    """'x = pi/4 + k*2pi eller x = -pi/4 + k2π, k ∈ Z' -> [(a, d), ...] i enheter av π.
    d = 0 betyder ett enstaka värde utan k."""
    t = re.sub(r",?\s*(k\s*(∈|i)\s*(ℤ|Z)|där k är (ett )?heltal|k heltal)\s*\.?$", "", text.strip())
    delar = []
    for d in _dela(t):
        d = d.replace("+-", "±")
        if "±" in d:
            delar += [d.replace("±", "+", 1), d.replace("±", "-", 1)]
        else:
            delar.append(d)
    fam = []
    for d in delar:
        u = tolka(d) / pi
        if u.free_symbols - {k_sym}:
            raise ValueError
        a = nsimplify(u.subs(k_sym, 0))
        dd = nsimplify(diff(u, k_sym))
        if diff(u, k_sym, 2) != 0 or not a.is_Rational or not dd.is_Rational:
            raise ValueError("inte en lösningsfamilj")
        fam.append((Rational(a), abs(Rational(dd))))
    return fam


def ratta_familj(kf, text):
    if R.UNGEFAR in text or R.DECIMAL.search(text):
        return {"status": "tolkningsfel",
                "meddelande": "Ange exakta vinklar med π, t.ex. pi/6, inte avrundade decimaltal."}
    try:
        elev = tolka_familjer(text)
    except Exception:
        return {"status": "tolkningsfel",
                "meddelande": "Jag kunde inte läsa lösningarna. Skriv t.ex. "
                              "x = pi/4 + k*2pi, x = -pi/4 + k*2pi."}
    if all(d == 0 for _, d in elev):
        return {"status": "fel",
                "meddelande": "Du har bara angett enstaka lösningar. Ekvationen har oändligt "
                              "många: lägg till ett helt antal perioder, t.ex. + k·2π där k är "
                              "ett heltal."}
    facit = [(Rational(a), Rational(d)) for a, d in kf["familjer"]]
    fv = familj_varden(facit)
    ev = set()
    for a, d in elev:
        ev |= familj_varden([(a, d)]) if d != 0 else ({a} if -4 <= a <= 4 else set())
    if ev == fv:
        return {"status": "ratt", "meddelande": "Rätt!"}
    extra = sorted(ev - fv, key=abs)
    saknas = sorted(fv - ev, key=abs)
    if extra:
        return {"status": "fel",
                "meddelande": "Några av dina x-värden är inte lösningar, t.ex. x = "
                              + pi_text(extra[0]) + ". Kontrollera perioden (k·2π eller k·π) "
                              "och vinklarna i enhetscirkeln."}
    return {"status": "fel",
            "meddelande": "Det saknas lösningar, t.ex. x = " + pi_text(saknas[0])
                          + ". " + kf.get("saknas_tips",
                                         "Finns det fler vinklar under ett varv som fungerar?")}


def ratta_hjalpvinkel(kf, text):
    try:
        elev = tolka(text)
        if elev.free_symbols - {x}:
            raise ValueError
    except Exception:
        return {"status": "tolkningsfel",
                "meddelande": "Jag kunde inte läsa svaret. Skriv t.ex. 2sin(x + pi/6)."}
    facit = sympify(kf["uttryck"])
    lika = simplify(expand_trig(elev - facit)) == 0
    if not lika:
        return {"status": "fel",
                "meddelande": "Inte rätt. Kontrollera genom att sätta in x = 0 i både uppgiften "
                              "och ditt svar. Öppna nästa steg om du vill ha hjälp."}
    # Formen kontrolleras innan SymPy skriver om (sin(x − π/3) blir annars −cos(x + π/6)).
    ra = tolka(text, evaluate=False)
    if ra.is_Add or ra.has(cos) or len(ra.atoms(sin)) != 1:
        return {"status": "ej_forenklat",
                "meddelande": "Rätt värde, men skriv det som en enda sinusfunktion, "
                              "R·sin(x + φ)."}
    return {"status": "ratt", "meddelande": "Rätt!"}


RATTARE = {"exakt": ratta_exakt, "rotter": ratta_rotter, "familj": ratta_familj,
           "hjalpvinkel": ratta_hjalpvinkel, "val": K7.ratta_val}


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
