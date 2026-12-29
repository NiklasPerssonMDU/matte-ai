"""Uppgiftsmallar: förenkling av rationella uttryck.

Varje mall slumpar heltal inom ramar som ger "snygga" faktorer, skriver lösningen
steg för steg i kursens metodordning (se prompter/rationella_uttryck.md) och
kontrollerar allt med SymPy innan uppgiften lämnas ut. En uppgift som inte klarar
kontrollen kastas och en ny slumpas.

Kursens metodordning: bryt ut gemensam faktor -> konjugatregeln / kvadreringsreglerna
-> kvadratkomplettering + konjugatregeln -> förutsättningar -> förkorta faktorer.
Inga pq-formler, ingen polynomdivision, ingen "summa och produkt".

Körs både lokalt (python3 rationella.py) och i webbläsaren via Pyodide.
"""

import json
import random
import re

from sympy import (Add, Poly, Rational, Symbol, cancel, degree, expand, fraction,
                   gcd, igcd, lcm, solve, sympify)
from sympy.parsing.sympy_parser import (convert_xor,
                                        implicit_multiplication_application,
                                        parse_expr, rationalize,
                                        standard_transformations)

x = Symbol("x")
MINUS = "−"

KAPITEL = {
    "id": "rationella",
    "namn": "Repetition: rationella uttryck",
    "prompt": "rationella_uttryck.md",
    "nivaer": {
        "1": "1 – gemensam faktor eller en regel",
        "2": "2 – kvadratkomplettering, flera regler",
        "3": "3 – addition och subtraktion",
    },
}

FALT = [
    {"id": "svar", "etikett": "Ditt svar", "typ": "text",
     "platshallare": "t.ex. 3(x+4)/(x-2)", "tips": "Skriv x^2 för x²."},
    {"id": "villkor", "etikett": "Förutsättningar", "typ": "text",
     "platshallare": "t.ex. x != 2, x != -2 (lämna tomt om inga behövs)",
     "tips": "Skriv de x-värden som inte är tillåtna. != betyder inte lika med (≠), så "
             "x != 2 betyder att x inte får vara 2. Exempel: x != 2, x != -2"},
]
SUP = {2: "²", 3: "³", 4: "⁴"}


class KontrollFel(Exception):
    """En genererad uppgift klarade inte SymPy-kontrollen."""


# ---------------------------------------------------------------- formatering

def tal(r):
    """Rationellt tal som text: 3, −3, 5/2, −1/2."""
    r = Rational(r)
    s = str(abs(r))
    return (MINUS + s) if r < 0 else s


def poly(p):
    """Polynom i x med kursens skrivsätt: 3x² + 18x + 24."""
    p = expand(p)
    if p == 0:
        return "0"
    delar = []
    for (n,), c in Poly(p, x).terms():
        c = Rational(c)
        if n == 0:
            kropp = str(abs(c))
        else:
            xdel = "x" + SUP.get(n, "") if n > 1 else "x"
            kropp = xdel if abs(c) == 1 else str(abs(c)) + xdel
        if not delar:
            delar.append((MINUS if c < 0 else "") + kropp)
        else:
            delar.append((" " + MINUS + " " if c < 0 else " + ") + kropp)
    return "".join(delar)


def par(p):
    return "(" + poly(p) + ")"


def x_plus(h):
    """'x + 3', 'x − 1/2' (utan parentes)."""
    h = Rational(h)
    if h == 0:
        return "x"
    return "x " + (MINUS if h < 0 else "+") + " " + str(abs(h))


def toppniva_op(s):
    """Sant om s innehåller + eller − utanför parenteser (en summa)."""
    djup = 0
    for i, ch in enumerate(s):
        if ch == "(":
            djup += 1
        elif ch == ")":
            djup -= 1
        elif djup == 0 and ch in "+" + MINUS and i > 0:
            return True
    return False


def en_grupp(s):
    """Sant om s är ett enda tal, x-term eller en enda parentes."""
    if not toppniva_op(s) and "(" not in s:
        return True
    if s.startswith("(") and s.endswith(")"):
        djup = 0
        for i, ch in enumerate(s):
            djup += ch == "("
            djup -= ch == ")"
            if djup == 0 and i < len(s) - 1:
                return False
        return True
    return False


def brak(t, n):
    """Bråk på en rad: 3(x + 4)/(x − 2)."""
    if n == "1":
        return t
    t2 = "(" + t + ")" if toppniva_op(t) else t
    n2 = n if en_grupp(n) else "(" + n + ")"
    return t2 + "/" + n2


def villkor_text(rotter):
    rotter = sorted(set(Rational(r) for r in rotter))
    if len(rotter) == 2 and rotter[0] == -rotter[1]:
        return "x ≠ ±" + tal(rotter[1])
    return ", ".join("x ≠ " + tal(r) for r in rotter)


# ------------------------------------------------------- kursens metodsteg

def kvadratkomplettera(b, c):
    """Faktorisera x² + bx + c med kvadratkomplettering + konjugatregeln.

    Returnerar (textrader, faktor1, faktor2). Kräver heltalsrötter.
    """
    h = Rational(b, 2)
    d2 = h ** 2 - c
    d = d2 ** Rational(1, 2)
    if d2 <= 0 or not d.is_rational:
        raise KontrollFel("kvadratkompletteringen ger inga rationella faktorer")
    f1 = x + h - d
    f2 = x + h + d
    if expand(f1 * f2 - (x ** 2 + b * x + c)) != 0:
        raise KontrollFel("kvadratkompletteringen stämmer inte")
    c_txt = (" + " + str(c)) if c > 0 else (" " + MINUS + " " + str(-c))
    kvadrat = "(" + x_plus(h) + ")" + SUP[2]
    rad1 = (poly(x ** 2 + b * x + c) + " = " + kvadrat + " " + MINUS + " "
            + tal(h ** 2) + c_txt + " = " + kvadrat + " " + MINUS + " " + tal(d2))
    d_txt = tal(d) if d.is_integer else "(" + tal(d) + ")"
    rad2 = (kvadrat + " " + MINUS + " " + d_txt + SUP[2]
            + " = (" + x_plus(h) + " " + MINUS + " " + tal(d) + ")("
            + x_plus(h) + " + " + tal(d) + ") = " + par(f1) + par(f2))
    return [rad1, rad2], f1, f2


# ------------------------------------------------------------------- uppgift

def steg(rubrik, text):
    return {"rubrik": rubrik, "text": text}


def frac_del(t, n):
    return {"typ": "brak", "taljare": t, "namnare": n}


def op_del(o):
    return {"typ": "op", "op": o}


def ny_uppgift_dict(mall, niva, visning, original_delar, svar, svar_text,
                    stegs, kontroller):
    """Kontrollera allt med SymPy och bygg uppgiften.

    original_delar: lista av (tecken, täljare, nämnare) som sympy-uttryck.
    kontroller: lista av (beskrivning, vänsterled, högerled) som ska vara lika.
    """
    uttryck = sum(s * t / n for s, t, n in original_delar)
    namnare = [n for _, _, n in original_delar]
    rotter = set()
    for n in namnare:
        rotter |= set(solve(n, x))
    if not all(r.is_rational for r in rotter):
        raise KontrollFel("förutsättningarna är inte rationella")

    # 1. Varje mellansteg i lösningen stämmer.
    for beskr, v, h in kontroller:
        if expand(v - h) != 0:
            raise KontrollFel("steget stämmer inte: " + beskr)
    # 2. Svaret är lika med ursprungsuttrycket.
    if cancel(uttryck - svar) != 0:
        raise KontrollFel("svaret är inte lika med uppgiften")
    # 3. Svaret är fullständigt förkortat.
    t, n = fraction(cancel(svar))
    if gcd(t, n).free_symbols:
        raise KontrollFel("svaret går att förkorta mer")
    # 4. Uppgiften är inte trivial: något förkortas faktiskt bort, dvs. svarets
    #    nämnare har lägre grad än minsta gemensamma nämnare för uppgiften.
    mgn = namnare[0]
    for n_i in namnare[1:]:
        mgn = lcm(mgn, n_i)
    if degree(n, x) >= degree(expand(mgn), x):
        raise KontrollFel("inget att förkorta")

    villkor = villkor_text(rotter)
    uppgift_text = "Förenkla " + " ".join(
        "(" + d["taljare"] + ")/(" + d["namnare"] + ")" if d["typ"] == "brak" else d["op"]
        for d in visning) + "."
    return {
        "mall": mall,
        "niva": niva,
        "instruktion": "Förenkla uttrycket.",
        "uppgift_text": uppgift_text,
        "falt": FALT,
        "visning": visning,
        "steg": stegs,
        "svar": str(svar),
        "svar_text": svar_text,
        "villkor": villkor,
        "villkor_lista": [str(r) for r in sorted(rotter)],
    }


def slumpa_nollskilt(rng, lo, hi):
    while True:
        v = rng.randint(lo, hi)
        if v != 0:
            return v


# ---------------------------------------------------------------- mallarna

def mall_gemensam_faktor(rng):
    """Nivå 1: (kx + ka)/(x² + ax) = k/x."""
    k = rng.randint(2, 9)
    a = slumpa_nollskilt(rng, -9, 9)
    T = k * x + k * a
    N = x ** 2 + a * x
    svar = Rational(k) / x
    svar_text = brak(str(k), "x")
    villkor = villkor_text([0, -a])
    stegs = [
        steg("Ledtråd", "Finns det en faktor som alla termer i täljaren har gemensamt? "
             "Och en som alla termer i nämnaren har gemensamt?"),
        steg("Täljaren", "Bryt ut den gemensamma faktorn " + str(k) + ": "
             + poly(T) + " = " + str(k) + par(x + a)),
        steg("Nämnaren", "Bryt ut den gemensamma faktorn x: " + poly(N) + " = x" + par(x + a)),
        steg("Förutsättningar", "Nämnaren är 0 då x = 0 eller x = " + tal(-a)
             + ", så " + villkor + "."),
        steg("Förkorta", "Förkorta med den gemensamma faktorn " + par(x + a) + ": "
             + brak(str(k) + par(x + a), "x" + par(x + a)) + " = " + svar_text),
        steg("Svar", svar_text + ", " + villkor),
    ]
    kontroller = [("täljaren", T, k * (x + a)), ("nämnaren", N, x * (x + a))]
    return ny_uppgift_dict("Gemensam faktor", 1, [frac_del(poly(T), poly(N))],
                           [(1, T, N)], svar, svar_text, stegs, kontroller)


def mall_konjugat(rng):
    """Nivå 1: ((bx)² − a²)/(bx ± a) = bx ∓ a."""
    b = rng.choice([1, 1, 1, 2, 3])
    while True:
        a = rng.randint(1, 9)
        if igcd(a, b) == 1:   # annars finns en gemensam faktor att bryta ut först
            break
    s = rng.choice([1, -1])
    T = b ** 2 * x ** 2 - a ** 2
    N = b * x + s * a
    svar = b * x - s * a
    bx = "x" if b == 1 else "(" + str(b) + "x)"
    villkor = villkor_text([Rational(-s * a, b)])
    stegs = [
        steg("Ledtråd", "Känner du igen en av reglerna i täljaren? "
             "Två kvadrater med minustecken emellan."),
        steg("Täljaren", "Konjugatregeln: " + poly(T) + " = " + bx + SUP[2] + " "
             + MINUS + " " + str(a) + SUP[2] + " = " + par(b * x + a) + par(b * x - a)),
        steg("Nämnaren", poly(N) + " går inte att faktorisera mer."),
        steg("Förutsättningar", "Nämnaren är 0 då x = " + tal(Rational(-s * a, b))
             + ", så " + villkor + "."),
        steg("Förkorta", "Förkorta med den gemensamma faktorn " + par(N) + ": "
             + brak(par(b * x + a) + par(b * x - a), par(N)) + " = " + poly(svar)),
        steg("Svar", poly(svar) + ", " + villkor),
    ]
    kontroller = [("täljaren", T, (b * x + a) * (b * x - a))]
    return ny_uppgift_dict("Konjugatregeln", 1, [frac_del(poly(T), poly(N))],
                           [(1, T, N)], svar, poly(svar), stegs, kontroller)


def mall_kvadrering(rng):
    """Nivå 1: (x² ± 2ax + a²)/(m(x ± a)) = (x ± a)/m."""
    a = slumpa_nollskilt(rng, -9, 9)
    m = rng.choice([1, 1, 2, 3])
    T = (x + a) ** 2
    N = m * x + m * a
    svar = (x + a) / m
    svar_text = brak(poly(x + a), str(m))
    villkor = villkor_text([-a])
    tecken = "+" if a > 0 else MINUS
    regel = ("x" + SUP[2] + " " + tecken + " 2·" + str(abs(a)) + "·x + "
             + str(abs(a)) + SUP[2])
    stegs = [
        steg("Ledtråd", "Jämför täljaren med kvadreringsreglerna. "
             "Vilket tal är a och vilket är b?"),
        steg("Täljaren", "Kvadreringsregeln: " + poly(T) + " = " + regel + " = "
             + par(x + a) + SUP[2]),
        steg("Nämnaren", ("Bryt ut den gemensamma faktorn " + str(m) + ": " + poly(N)
                          + " = " + str(m) + par(x + a)) if m > 1
             else poly(N) + " går inte att faktorisera mer."),
        steg("Förutsättningar", "Nämnaren är 0 då x = " + tal(-a) + ", så " + villkor + "."),
        steg("Förkorta", "Förkorta med den gemensamma faktorn " + par(x + a) + ": "
             + brak(par(x + a) + par(x + a), (str(m) if m > 1 else "") + par(x + a))
             + " = " + svar_text),
        steg("Svar", svar_text + ", " + villkor),
    ]
    kontroller = [("täljaren", expand(T), (x + a) ** 2), ("nämnaren", N, m * (x + a))]
    return ny_uppgift_dict("Kvadreringsregeln", 1, [frac_del(poly(T), poly(N))],
                           [(1, expand(T), N)], svar, svar_text, stegs, kontroller)


def _pq(rng):
    """Två olika nollskilda heltal p, q med q ≠ ±p (så att täljaren kräver
    kvadratkomplettering och inte är en konjugat- eller kvadreringsregel)."""
    while True:
        p = slumpa_nollskilt(rng, -7, 7)
        q = slumpa_nollskilt(rng, -7, 7)
        if q not in (p, -p):
            return p, q


def mall_kvadratkomplettering(rng):
    """Nivå 2: ((x + p)(x + q))/(x² − p²) = (x + q)/(x − p)."""
    p, q = _pq(rng)
    T = expand((x + p) * (x + q))
    N = x ** 2 - p ** 2
    svar = (x + q) / (x - p)
    svar_text = brak(poly(x + q), poly(x - p))
    villkor = villkor_text([p, -p])
    rader, f1, f2 = kvadratkomplettera(p + q, p * q)
    stegs = [
        steg("Ledtråd", "Täljaren är varken en kvadreringsregel eller konjugatregeln. "
             "Vilken metod använder vi då? Börja med nämnaren om du vill."),
        steg("Täljaren, kvadratkomplettera", rader[0]),
        steg("Täljaren, konjugatregeln", rader[1]),
        steg("Nämnaren", "Konjugatregeln: " + poly(N) + " = x" + SUP[2] + " " + MINUS + " "
             + str(abs(p)) + SUP[2] + " = " + par(x + p) + par(x - p)),
        steg("Förutsättningar", "Nämnaren är 0 då x = " + tal(p) + " eller x = "
             + tal(-p) + ", så " + villkor + "."),
        steg("Förkorta", "Förkorta med den gemensamma faktorn " + par(x + p) + ": "
             + brak(par(x + p) + par(x + q), par(x + p) + par(x - p)) + " = " + svar_text),
        steg("Svar", svar_text + ", " + villkor),
    ]
    kontroller = [("täljaren", T, f1 * f2), ("nämnaren", N, (x + p) * (x - p))]
    return ny_uppgift_dict("Kvadratkomplettering", 2, [frac_del(poly(T), poly(N))],
                           [(1, T, N)], svar, svar_text, stegs, kontroller)


def mall_flera_regler(rng):
    """Nivå 2: k(x + p)(x + q) / (x² − p²) eller /(x + p)²."""
    p, q = _pq(rng)
    k = rng.randint(2, 5)
    T = expand(k * (x + p) * (x + q))
    konj = rng.random() < 0.5
    if konj:
        N = x ** 2 - p ** 2
        andra = x - p
        n_steg = ("Konjugatregeln: " + poly(N) + " = x" + SUP[2] + " " + MINUS + " "
                  + str(abs(p)) + SUP[2] + " = " + par(x + p) + par(x - p))
        n_fakt = par(x + p) + par(x - p)
        rotter = [p, -p]
    else:
        N = expand((x + p) ** 2)
        andra = x + p
        tecken = "+" if p > 0 else MINUS
        n_steg = ("Kvadreringsregeln: " + poly(N) + " = x" + SUP[2] + " " + tecken
                  + " 2·" + str(abs(p)) + "·x + " + str(abs(p)) + SUP[2]
                  + " = " + par(x + p) + SUP[2])
        n_fakt = par(x + p) + par(x + p)
        rotter = [-p]
    svar = k * (x + q) / andra
    svar_text = brak(str(k) + par(x + q), poly(andra))
    villkor = villkor_text(rotter)
    rader, f1, f2 = kvadratkomplettera(p + q, p * q)
    nollst = " eller ".join("x = " + tal(r) for r in sorted(set(rotter)))
    stegs = [
        steg("Ledtråd", "Har alla termer i täljaren en gemensam faktor? Bryt ut den först."),
        steg("Täljaren, bryt ut", "Bryt ut den gemensamma faktorn " + str(k) + ": "
             + poly(T) + " = " + str(k) + par(T / k)),
        steg("Täljaren, kvadratkomplettera", "Parentesen: " + rader[0]),
        steg("Täljaren, konjugatregeln", rader[1]
             + ". Alltså är täljaren " + str(k) + par(f1) + par(f2) + "."),
        steg("Nämnaren", n_steg),
        steg("Förutsättningar", "Nämnaren är 0 då " + nollst + ", så " + villkor + "."),
        steg("Förkorta", "Förkorta med den gemensamma faktorn " + par(x + p) + ": "
             + brak(str(k) + par(x + p) + par(x + q), n_fakt) + " = " + svar_text),
        steg("Svar", svar_text + ", " + villkor),
    ]
    kontroller = [("utbrytning", T, k * expand(T / k)), ("täljaren", T, k * f1 * f2),
                  ("nämnaren", N, (x + p) * andra)]
    return ny_uppgift_dict("Utbrytning och flera regler", 2,
                           [frac_del(poly(T), poly(N))], [(1, T, N)], svar, svar_text,
                           stegs, kontroller)


def mall_subtraktion(rng):
    """Nivå 3: A/(x − a) − 2aA/(x² − a²) = A/(x + a)  (eller med + och tecken bytt)."""
    a = rng.randint(1, 6)
    A = rng.randint(1, 4)
    B = 2 * a * A
    N2 = x ** 2 - a ** 2
    if rng.random() < 0.5:
        s, f, rest, op = -1, x - a, x + a, MINUS     # A/(x−a) − B/(x²−a²)
    else:
        s, f, rest, op = 1, x + a, x - a, "+"        # A/(x+a) + B/(x²−a²)
    taljare_ihop = expand(A * rest + s * B)          # = A·f
    svar = Rational(A) / rest
    svar_text = brak(str(A), par(rest))
    villkor = villkor_text([a, -a])
    A_rest = (str(A) if A > 1 else "") + par(rest)
    stegs = [
        steg("Ledtråd", "Faktorisera nämnarna först. Vilken är minsta gemensamma nämnare?"),
        steg("Nämnarna", "Konjugatregeln: " + poly(N2) + " = x" + SUP[2] + " " + MINUS
             + " " + str(a) + SUP[2] + " = " + par(x + a) + par(x - a)
             + ". Minsta gemensamma nämnare är " + par(x + a) + par(x - a) + "."),
        steg("Förläng", "Förläng det första bråket med " + par(rest) + ": "
             + brak(str(A), par(f)) + " = " + brak(A_rest, par(f) + par(rest))),
        steg("Slå ihop", brak(A_rest, par(x + a) + par(x - a)) + " " + op + " "
             + brak(str(B), par(x + a) + par(x - a)) + " = "
             + brak(poly(taljare_ihop), par(x + a) + par(x - a))),
        steg("Förenkla täljaren", ("Bryt ut " + str(A) + ": " + poly(taljare_ihop)
                                   + " = " + str(A) + par(f)) if A > 1
             else "Täljaren är " + par(f) + ", samma faktor som finns i nämnaren."),
        steg("Förutsättningar", "Nämnarna är 0 då x = " + str(a) + " eller x = "
             + tal(-a) + ", så " + villkor + "."),
        steg("Förkorta", "Förkorta med den gemensamma faktorn " + par(f) + ": "
             + brak((str(A) if A > 1 else "") + par(f), par(x + a) + par(x - a))
             + " = " + svar_text),
        steg("Svar", svar_text + ", " + villkor),
    ]
    kontroller = [("nämnaren", N2, (x + a) * (x - a)), ("täljaren", taljare_ihop, A * f)]
    visning = [frac_del(str(A), poly(f)), op_del(op), frac_del(str(B), poly(N2))]
    return ny_uppgift_dict("Addition och subtraktion", 3, visning,
                           [(1, A, f), (s, B, N2)], svar, svar_text, stegs, kontroller)


MALLAR = {
    "gemensam_faktor": mall_gemensam_faktor,
    "konjugat": mall_konjugat,
    "kvadrering": mall_kvadrering,
    "kvadratkomplettering": mall_kvadratkomplettering,
    "flera_regler": mall_flera_regler,
    "subtraktion": mall_subtraktion,
}

NIVAER = {
    1: ["gemensam_faktor", "konjugat", "kvadrering"],
    2: ["kvadratkomplettering", "flera_regler"],
    3: ["subtraktion"],
}


def generera(mall=None, niva=None, seed=None, forsok=50):
    """Generera en kontrollerad uppgift. Ange mall eller nivå (annars slumpas)."""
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


# ------------------------------------------------------------- rätta svaret

# rationalize: decimaltal läses exakt (0.5 -> 1/2), aldrig som avrundade flyttal.
_TRANSF = standard_transformations + (implicit_multiplication_application, convert_xor,
                                      rationalize)
UNGEFAR = "\u2248"   # ≈
DECIMAL = re.compile(r"\d[.,]\d")
EXAKT_TIPS = (" Använd exakta värden (heltal och bråk, t.ex. 1/3), inte avrundade "
              "decimaltal.")


def tolka(text, evaluate=True):
    t = (text.replace(MINUS, "-").replace("·", "*").replace("²", "^2")
         .replace("³", "^3").replace("X", "x").strip())
    t = re.sub(r"(\d),(\d)", r"\1.\2", t)   # decimalkomma: 0,5 -> 0.5 (läses exakt)
    if not t:
        raise ValueError("tomt svar")
    uttr = parse_expr(t, local_dict={"x": x}, transformations=_TRANSF,
                      evaluate=evaluate)
    if uttr.free_symbols - {x}:
        raise ValueError("bara variabeln x får finnas i svaret")
    return uttr


def kontrollera_svar(facit, text):
    """Jämför studentens svar med facit. Returnerar status och meddelande."""
    if UNGEFAR in text:
        return {"status": "tolkningsfel",
                "meddelande": "Svaret ska vara exakt, så det ska inte innehålla ≈. "
                              "Förenkla med bråk i stället för avrundade decimaltal."}
    try:
        elev = tolka(text)
    except Exception:
        return {"status": "tolkningsfel",
                "meddelande": "Jag kunde inte läsa svaret. Skriv t.ex. 3(x+4)/(x-2) "
                              "eller 1/(x+1). Använd ^ för upphöjt."}
    facit = sympify(facit, locals={"x": x})
    if cancel(elev - facit) != 0:
        return {"status": "fel",
                "meddelande": "Inte rätt. Kontrollera genom att sätta in ett tal, t.ex. "
                              "x = 1, i både uppgiften och ditt svar. Öppna nästa steg om "
                              "du vill ha hjälp."
                              + (EXAKT_TIPS if DECIMAL.search(text) else "")}
    # Läs svaret igen utan att SymPy förkortar automatiskt, för att se om
    # studenten själv har förkortat färdigt.
    oeval = tolka(text, evaluate=False)
    if isinstance(oeval, Add) and fraction(cancel(elev))[1] != 1:
        return {"status": "ej_forenklat",
                "meddelande": "Rätt värde, men skriv svaret som ett enda bråk."}
    t, n = fraction(oeval)
    if gcd(expand(t), expand(n)).free_symbols:
        return {"status": "ej_forenklat",
                "meddelande": "Rätt värde, men svaret går att förkorta mer. "
                              "Finns det en faktor kvar i både täljare och nämnare?"}
    return {"status": "ratt", "meddelande": "Rätt svar!"}


# ------------------------------------------------- rätta förutsättningarna

# Ett tal: valfritt tecken, heltal eller decimaltal (punkt eller komma utan
# mellanslag, t.ex. 0.5 eller 0,5), valfritt "/nämnare".
_TAL = re.compile(r"(±|\+-|\+/-|-|\+)?\s*(\d+(?:[.,]\d+)?)(?:\s*/\s*(\d+))?")


def tolka_villkor(text):
    """Läs ut de förbjudna x-värdena ur t.ex. 'x ≠ 2, x ≠ −2', 'x≠±2' eller '2, -2'."""
    t = text.replace(MINUS, "-").replace("\u2212", "-")
    t = re.sub(r"x\s*(≠|!=|=/=|<>)", " ", t)
    if re.search(r"\d\s*x|x\s*\^|x\s*[+*/-]\s*\d", t):
        raise ValueError("skriv bara de x-värden som inte är tillåtna")
    varden = set()
    for tecken, taljare, namnare in _TAL.findall(t):
        v = Rational(taljare.replace(",", ".")) / (int(namnare) if namnare else 1)
        if tecken in ("±", "+-", "+/-"):
            varden |= {v, -v}
        else:
            varden.add(-v if tecken == "-" else v)
    rest = _TAL.sub(" ", t)
    if re.sub(r"(och|,|;|x|\s)", "", rest):
        raise ValueError("okända tecken")
    return varden


def kontrollera_villkor(facit_svar, facit_lista, text):
    """Jämför studentens förutsättningar med de x-värden där uppgiftens nämnare är 0."""
    facit = {Rational(v) for v in facit_lista}
    if not text.strip():
        if not facit:
            return {"status": "ratt", "meddelande": ""}
        return {"status": "tom",
                "meddelande": "Påminnelse: glöm inte förutsättningarna. För vilka x är "
                              "nämnaren i uppgiften lika med 0?"}
    if UNGEFAR in text:
        return {"status": "tolkningsfel",
                "meddelande": "Förutsättningarna ska vara exakta värden, inte ungefärliga (≈)."
                              + EXAKT_TIPS}
    # Ett ensamt = (inte del av != eller =/=): studenten menar troligen "inte lika med".
    if re.search(r"(?<![!=/<])=(?![=/])", text):
        return {"status": "tolkningsfel",
                "meddelande": "Du har skrivit =. Förutsättningarna anger vilka värden x inte "
                              "får ha, så skriv != (inte lika med), t.ex. x != 2."}
    try:
        elev = tolka_villkor(text)
    except Exception:
        return {"status": "tolkningsfel",
                "meddelande": "Jag kunde inte läsa förutsättningarna. Skriv t.ex. "
                              "x != 2, x != -2 (!= betyder inte lika med)."}
    if not facit:
        return {"status": "fel",
                "meddelande": "Här behövs inga förutsättningar: nämnaren blir aldrig 0."}
    if elev == facit:
        return {"status": "ratt", "meddelande": "Förutsättningarna stämmer."}
    # Vanligt fel: bara nämnaren i det förkortade svaret, inte i uppgiften.
    n = fraction(cancel(sympify(facit_svar, locals={"x": x})))[1]
    efter = set(solve(n, x)) if n.free_symbols else set()
    if elev == efter and efter != facit:
        return {"status": "fel",
                "meddelande": "Förutsättningarna ska gälla den ursprungliga uppgiften, "
                              "innan du förkortar. Titta på nämnaren i uppgiften igen."}
    if DECIMAL.search(text) and len(elev) == len(facit):
        return {"status": "fel",
                "meddelande": "Minst ett värde stämmer inte exakt." + EXAKT_TIPS}
    if elev < facit:
        return {"status": "fel",
                "meddelande": "Det saknas minst ett x-värde. Vilka x gör någon nämnare "
                              "i uppgiften lika med 0?"}
    return {"status": "fel",
            "meddelande": "Minst ett av dina x-värden gör inte nämnaren lika med 0. "
                          "Sätt in värdena i nämnaren och kontrollera."}


# --------------------------------------------------- gränssnitt mot webbsidan

def info_json():
    return json.dumps(KAPITEL, ensure_ascii=False)


def ratta_json(uppgift_json, svar_json):
    """Samma gränssnitt som övriga kapitelmoduler: {fält-id: resultat}."""
    u, svar = json.loads(uppgift_json), json.loads(svar_json)
    return kontrollera_json(u["svar"], svar.get("svar", ""),
                            json.dumps(u["villkor_lista"]), svar.get("villkor", ""))


def generera_json(mall=None, niva=None):
    return json.dumps(generera(mall=mall or None, niva=int(niva) if niva else None),
                      ensure_ascii=False)


def kontrollera_json(facit, text, villkor_lista_json="[]", villkor_text=""):
    """Rätta svar och förutsättningar. Skriver studenten förutsättningarna efter ett
    kommatecken i svarsrutan ("x+2, x ≠ −2") och lämnar förutsättningsrutan tom,
    används det som står efter kommat."""
    if "," in text and not villkor_text.strip():
        fore, efter = text.split(",", 1)
        if re.search(r"≠|!=|=/=", efter):   # inte decimalkomma, t.ex. 0,5/x
            text, villkor_text = fore, efter
    svar = (kontrollera_svar(facit, text) if text.strip()
            else {"status": "tomt", "meddelande": ""})
    villkor = kontrollera_villkor(facit, json.loads(villkor_lista_json), villkor_text)
    return json.dumps({"svar": svar, "villkor": villkor}, ensure_ascii=False)


if __name__ == "__main__":
    for namn in MALLAR:
        u = generera(mall=namn, seed=1)
        print("=" * 70)
        print(u["mall"], "(nivå", str(u["niva"]) + ")")
        print("Uppgift:", " ".join(
            brak(d["taljare"], d["namnare"]) if d["typ"] == "brak" else d["op"]
            for d in u["visning"]))
        for s in u["steg"]:
            print("  -", s["rubrik"] + ":", s["text"])
