"""Uppgiftsmallar: kapitel 7, Funktionsbegreppet.

Bygger på kursbokens kapitel 7 (sammanfattat i metoder/kap07_funktionsbegreppet.md):
definitionsmängd, delregler, sammansättning, invers och jämn/udda. Varje mall slumpar
tal, skriver lösningen steg för steg med bokens metod och notation och kontrollerar
facit med SymPy innan uppgiften lämnas ut. En uppgift som inte klarar kontrollen
kastas och en ny slumpas.

Bokens metoder som mallarna följer:
  - D_f, om inget annat sägs: alla x där uttrycket är meningsfullt
    (under rottecken >= 0, nämnare != 0).
  - Intervall med bokens hakar: [a,b], ]a,b[, [a,∞[.
  - (f∘g)(x) = f(g(x)): ersätt varje x i den yttre funktionen med den inre.
  - Invers: sätt y = f(x), lös ut x som ett uttryck i y, D_{f⁻¹} = V_f. Byt sedan
    namn på variabeln till x.
  - Jämn/udda: beräkna f(−x) och jämför med f(x) och −f(x).
Ingen derivata (kommer senare i boken).

Körs både lokalt (python3 kap07.py) och i webbläsaren via Pyodide.
"""

import json
import random
import re

from sympy import (FiniteSet, Interval, Piecewise, Rational, S, Symbol, Union, expand,
                   oo, simplify, sqrt, srepr, sympify)
from sympy.parsing.sympy_parser import parse_expr

import rationella as R
from rationella import MINUS, SUP, KontrollFel, poly, steg, tal, x

y = Symbol("y")

KAPITEL = {
    "id": "kap07",
    "namn": "Kapitel 7 – Funktionsbegreppet",
    "prompt": "kap07_funktionsbegreppet.md",
    "nivaer": {
        "1": "1 – definitionsmängd, delregler, jämn/udda",
        "2": "2 – två villkor, sammansättning, linjär invers",
        "3": "3 – invers med restriktion",
    },
}

INV = "f⁻¹"
D_INV = "D_f⁻¹"


# ---------------------------------------------------------------- formatering

def grans(v):
    if v == oo:
        return "∞"
    if v == -oo:
        return MINUS + "∞"
    return tal(v)


def mangd_text(M):
    """Mängd med bokens notation: ℝ, [1,∞[, ]−∞,2[ ∪ ]2,∞[."""
    if M == S.Reals:
        return "ℝ"
    if isinstance(M, Interval):
        v = "]" if (M.left_open or M.start == -oo) else "["
        h = "[" if (M.right_open or M.end == oo) else "]"
        return v + grans(M.start) + "," + grans(M.end) + h
    if isinstance(M, Union):
        return " ∪ ".join(mangd_text(d) for d in sorted(M.args, key=lambda d: d.inf))
    raise ValueError("kan inte skriva mängden " + str(M))


def rot(inre):
    """√x eller √(x − 3)."""
    return "√" + inre if inre == "x" else "√(" + inre + ")"


def sats_in(text, v):
    """Ersätt x i en polynomtext med talet v: '2x² − x' med v = −1 -> '2·(−1)² − (−1)'."""
    v = Rational(v)
    vs = tal(v) if (v >= 0 and v.is_integer) else "(" + tal(v) + ")"
    t = re.sub(r"(\d)x", lambda m: m.group(1) + "·" + vs, text)
    return t.replace("x", vs)


def poly_minus_x(p):
    """Polynomtext med x utbytt mot (−x): 2x³ − 5x -> 2(−x)³ − 5(−x)."""
    return poly(p).replace("x", "(" + MINUS + "x)")


def visa_text(t):
    return {"typ": "text", "text": t}


def visa_rad():
    return {"typ": "rad"}


# ------------------------------------------------------------ hjälp för mallar

def los_olikhet(a, b, strikt=False):
    """Lös a·x + b ≥ 0 (> 0 om strikt) steg för steg. Returnerar (text, mängd)."""
    op = ">" if strikt else "≥"
    vand = {"≥": "≤", ">": "<"}[op]
    g = Rational(-b, a)
    delar = [poly(a * x + b) + " " + op + " 0"]
    if a != 1:
        delar.append(poly(a * x) + " " + op + " " + tal(-b))
    if a > 0:
        delar.append("x " + op + " " + tal(g))
        M = Interval(g, oo, strikt, True)
    else:
        delar.append("x " + vand + " " + tal(g))
        M = Interval(-oo, g, True, strikt)
    text = " ⇔ ".join(delar)
    if a < 0:
        text += " (olikheten vänder när vi delar med " + tal(a) + ")"
    return text, M


def villkor_ord(M):
    """Mängden som villkor i ord: 'x ≥ 3', 'x ≥ 3 och x ≠ 5', 'x ≠ ±2'."""
    if M == S.Reals:
        return "alla x"
    if isinstance(M, Interval):
        if M.start == -oo:
            return "x " + ("<" if M.right_open else "≤") + " " + tal(M.end)
        if M.end == oo:
            return "x " + (">" if M.left_open else "≥") + " " + tal(M.start)
        return (tal(M.start) + (" < " if M.left_open else " ≤ ") + "x"
                + (" < " if M.right_open else " ≤ ") + tal(M.end))
    # Union av intervall: hålet/hålen är uteslutna punkter.
    delar = sorted(M.args, key=lambda d: d.inf)
    hal = [delar[i].end for i in range(len(delar) - 1) if delar[i].end == delar[i + 1].start]
    yttre = Interval(delar[0].start, delar[-1].end, delar[0].left_open, delar[-1].right_open)
    if len(hal) != len(delar) - 1:
        raise ValueError("oväntad mängd " + str(M))
    if yttre == S.Reals:
        return R.villkor_text(hal)
    return villkor_ord(yttre) + " och " + R.villkor_text(hal)


def provpunkter(M, extra=()):
    """Rationella punkter nära ändpunkterna, för att kontrollera en mängd."""
    gr = {0}
    for d in (M.args if isinstance(M, Union) else [M]):
        for e in (d.inf, d.sup):
            if e.is_finite:
                gr.add(e)
    gr |= set(extra)
    pkt = set()
    for g in gr:
        for d in (0, Rational(1, 3), 1, 3, -Rational(1, 3), -1, -3):
            pkt.add(Rational(g) + d)
    return sorted(pkt)


def definierad(f, p):
    v = f.subs(x, p)
    return bool(v.is_real and v.is_finite)


def kontrollera_df(f, M, extra=()):
    """Kontroll av facit: f är definierad i exakt de provpunkter som ligger i M."""
    for p in provpunkter(M, extra):
        if definierad(f, p) != bool(M.contains(p)):
            raise KontrollFel("definitionsmängden stämmer inte i x = " + str(p))


def inre_punkter(M, n=6):
    """Några punkter som säkert ligger i M (för att jämföra uttryck numeriskt)."""
    # Först några små heltal (bra att föreslå för studenten), sedan "ojämna" bråk så att
    # en jämförelse i punkterna inte råkar stämma för ett fel svar.
    heltal = sorted((Rational(j) for j in range(-12, 13)), key=lambda v: (bool(v == 0), abs(v), bool(v < 0)))
    brak = sorted((Rational(k, 7) + j for j in range(-12, 13) for k in (1, 3, 5)), key=abs)
    hel = [p for p in heltal if M.contains(p) == True][:n // 2]   # noqa: E712 (SymPy)
    return hel + [p for p in brak if M.contains(p) == True][:n - len(hel)]   # noqa: E712


# ------------------------------------------------------------------- fälttyper

TIPS_MANGD = ("Skriv ∞ som oo. Intervall som i boken: [a,b] med ändpunkterna, ]a,b[ utan. "
              "Eller villkor: x >= 1, x != 2 (>= betyder ≥, != betyder inte lika med). "
              "Alla reella tal: R.")
TIPS_UTTRYCK = "Skriv x^2 för x² och sqrt(x-1) för √(x − 1)."


def falt_mangd(fid, etikett, M, vad="funktionen"):
    return ({"id": fid, "etikett": etikett, "typ": "text",
             "platshallare": "t.ex. [3,oo[ eller x >= 3", "tips": TIPS_MANGD},
            {"typ": "mangd", "mangd": srepr(M), "vad": vad})


def falt_uttryck(fid, etikett, uttr, punkter, platshallare, fel=(), y_ok=False):
    """fel: lista av (uttryck, meddelande) för vanliga felsvar."""
    return ({"id": fid, "etikett": etikett, "typ": "text", "platshallare": platshallare,
             "tips": TIPS_UTTRYCK},
            {"typ": "uttryck", "uttryck": srepr(uttr), "punkter": [str(p) for p in punkter],
             "fel": [[srepr(u), m] for u, m in fel], "y_ok": y_ok})


def falt_tal(fid, etikett, v):
    return ({"id": fid, "etikett": etikett, "typ": "text", "platshallare": "t.ex. 3 eller 1/2",
             "tips": "Svara exakt, med heltal eller bråk."},
            {"typ": "tal", "varde": str(v)})


def falt_val(fid, etikett, alternativ, ratt):
    return ({"id": fid, "etikett": etikett, "typ": "val", "alternativ": alternativ},
            {"typ": "val", "ratt": ratt})


def uppgift(mall, niva, instruktion, visning, uppgift_text, falt, stegs):
    return {
        "mall": mall,
        "niva": niva,
        "instruktion": instruktion,
        "visning": visning,
        "uppgift_text": uppgift_text,
        "falt": [f for f, _ in falt],
        "facit": {f["id"]: k for f, k in falt},
        "steg": stegs,
    }


# ---------------------------------------------------------------- mallarna

LEDTRAD_DF = ("Om inget sägs om D_f består definitionsmängden av alla x där "
              "funktionsuttrycket är meningsfullt. ")


def mall_df_rot(rng):
    """Nivå 1: D_f för f(x) = √(ax + b)."""
    a = rng.choice([1, 1, 2, 3, -1, -2])
    b = R.slumpa_nollskilt(rng, -9, 9)
    f = sqrt(a * x + b)
    text, M = los_olikhet(a, b)
    ftext = "f(x) = " + rot(poly(a * x + b))
    kontrollera_df(f, M)
    stegs = [
        steg("Ledtråd", LEDTRAD_DF + "Vad måste gälla för det som står under rottecknet?"),
        steg("Villkor", "Uttrycket under rottecknet får inte vara negativt: "
             + poly(a * x + b) + " ≥ 0."),
        steg("Lös olikheten", text + "."),
        steg("Svar", "D_f = " + mangd_text(M) + ", dvs. " + villkor_ord(M) + "."),
    ]
    return uppgift("Definitionsmängd, rottecken", 1, "Bestäm definitionsmängden D_f.",
                   [visa_text(ftext)], ftext + ". Bestäm definitionsmängden D_f.",
                   [falt_mangd("df", "Definitionsmängd D_f", M)], stegs)


def mall_df_brak(rng):
    """Nivå 1: D_f för f(x) = k/(x² − a²) eller k/(x² + a²)."""
    a = rng.randint(1, 6)
    k = rng.randint(1, 9)
    plus = rng.random() < 0.3
    N = x ** 2 + a ** 2 if plus else x ** 2 - a ** 2
    f = k / N
    ftext = "f(x) = "
    if plus:
        M = S.Reals
        villkor = ("x² ≥ 0 för alla x, så " + poly(N) + " ≥ " + str(a ** 2)
                   + " > 0. Nämnaren blir alltså aldrig 0.")
    else:
        M = S.Reals - FiniteSet(-a, a)
        villkor = (poly(N) + " = 0 ⇔ x² = " + str(a ** 2) + " ⇔ x = ±" + str(a)
                   + ". Alltså x ≠ ±" + str(a) + ".")
    kontrollera_df(f, M)
    stegs = [
        steg("Ledtråd", LEDTRAD_DF + "När saknar ett bråk mening?"),
        steg("Villkor", "Nämnaren får inte vara 0. " + villkor),
        steg("Svar", "D_f = " + mangd_text(M)
             + ("" if plus else ", dvs. " + villkor_ord(M)) + "."),
    ]
    return uppgift("Definitionsmängd, bråk", 1, "Bestäm definitionsmängden D_f.",
                   [visa_text(ftext), R.frac_del(str(k), poly(N))],
                   ftext + str(k) + "/(" + poly(N) + "). Bestäm definitionsmängden D_f.",
                   [falt_mangd("df", "Definitionsmängd D_f", M)], stegs)


def mall_df_tva_villkor(rng):
    """Nivå 2: D_f för f(x) = √(x − b) + k/(x − a) (eller √(b − x))."""
    s = rng.choice([1, -1])
    b = rng.randint(-6, 6)
    while True:
        a = rng.randint(-8, 8)
        if a != b:
            break
    k = rng.randint(1, 5)
    f = sqrt(s * (x - b)) + k / (x - a)
    if s == 1:
        inre = poly(x - b)
    else:
        inre = (tal(b) + " " + MINUS + " x") if b != 0 else MINUS + "x"
    text, M_rot = los_olikhet(s, -s * b)
    text = text.replace(poly(s * x - s * b), inre, 1)
    M = M_rot - FiniteSet(a)
    kontrollera_df(f, M, extra=[a])
    if M_rot.contains(a):
        kombinera = ("Båda villkoren ska gälla: " + villkor_ord(M_rot) + " och x ≠ "
                     + tal(a) + ".")
    else:
        kombinera = ("x = " + tal(a) + " uppfyller ändå inte " + villkor_ord(M_rot)
                     + ", så villkor 2 tar inte bort något mer.")
    ftext = "f(x) = " + rot(inre) + " +"
    stegs = [
        steg("Ledtråd", LEDTRAD_DF + "Här finns två saker som kan göra uttrycket "
             "meningslöst. Vilka?"),
        steg("Villkor 1, rottecknet", "Uttrycket under rottecknet får inte vara negativt: "
             + text + "."),
        steg("Villkor 2, nämnaren", "Nämnaren får inte vara 0: " + poly(x - a)
             + " ≠ 0 ⇔ x ≠ " + tal(a) + "."),
        steg("Kombinera", kombinera),
        steg("Svar", "D_f = " + mangd_text(M) + ", dvs. " + villkor_ord(M) + "."),
    ]
    return uppgift("Definitionsmängd, två villkor", 2, "Bestäm definitionsmängden D_f.",
                   [visa_text(ftext), R.frac_del(str(k), poly(x - a))],
                   "f(x) = " + rot(inre) + " + " + str(k) + "/(" + poly(x - a)
                   + "). Bestäm definitionsmängden D_f.",
                   [falt_mangd("df", "Definitionsmängd D_f", M)], stegs)


def _delregel(rng):
    """En delregel: (sympy-uttryck, text)."""
    typ = rng.choice(["konst", "lin", "lin", "kvad"])
    if typ == "konst":
        c = rng.randint(-4, 5)
        return S(c), tal(c)
    if typ == "lin":
        m = rng.choice([1, -1, 2, -2, 3])
        n = rng.randint(-5, 5)
        return m * x + n, poly(m * x + n)
    c = rng.randint(-3, 3)
    return x ** 2 + c, poly(x ** 2 + c)


def mall_delregler(rng):
    """Nivå 1: funktionsvärden för en funktion med tre delregler."""
    p0 = rng.randint(-5, -1)
    p1 = p0 + rng.randint(2, 4)
    p2 = p1 + rng.randint(2, 4)
    p3 = p2 + rng.randint(1, 3)
    regler = [_delregel(rng) for _ in range(3)]
    intervall = [(p0, p1, True), (p1, p2, True), (p2, p3, False)]   # sista: ≤ p3

    def villkor(i):
        a, b, oppen = intervall[i]
        return tal(a) + " ≤ x " + ("<" if oppen else "≤") + " " + tal(b)

    def vilken(v):
        for i, (a, b, oppen) in enumerate(intervall):
            if a <= v and (v < b or (not oppen and v == b)):
                return i
        raise KontrollFel("värdet ligger utanför D_f")

    fpw = Piecewise((regler[0][0], (x >= p0) & (x < p1)),
                    (regler[1][0], (x >= p1) & (x < p2)),
                    (regler[2][0], (x >= p2) & (x <= p3)))
    v1 = rng.choice([p1, p2])                                   # en intervallgräns
    while True:
        v2 = Rational(rng.randint(2 * p0, 2 * p3), 2)
        if v2 not in (p1, p2, v1):
            break
    falt, stegs = [], [steg("Ledtråd", "Ta reda på vilket intervall x-värdet ligger i. "
                            "Var noga vid gränserna: står det < eller ≤?")]
    for nr, v in enumerate([v1, v2], 1):
        i = vilken(v)
        uttr, utext = regler[i]
        varde = uttr.subs(x, v)
        if fpw.subs(x, v) != varde:
            raise KontrollFel("funktionsvärdet stämmer inte")
        grans_txt = ""
        if v in (p1, p2):
            annan = i - 1 if v == intervall[i][0] else i + 1
            if 0 <= annan < 3:
                grans_txt = (" (inte " + villkor(annan) + ", eftersom " + tal(v)
                             + " < " + tal(v) + " inte gäller)")
        if uttr.free_symbols:
            rakning = sats_in(utext, v) + " = " + tal(varde)
        else:
            rakning = tal(varde)
        stegs.append(steg("f(" + tal(v) + ")", "x = " + tal(v) + " uppfyller " + villkor(i)
                          + grans_txt + ", så vi använder delregeln " + utext + ": f("
                          + tal(v) + ") = " + rakning + "."))
        falt.append(falt_tal("v" + str(nr), "f(" + tal(v) + ")", varde))
    stegs.append(steg("Svar", "f(" + tal(v1) + ") = " + tal(regler[vilken(v1)][0].subs(x, v1))
                      + " och f(" + tal(v2) + ") = "
                      + tal(regler[vilken(v2)][0].subs(x, v2)) + "."))
    rader = [[t, villkor(i)] for i, (_, t) in enumerate(regler)]
    uppg_txt = ("f(x) = " + "; ".join(t + " då " + villkor(i) for i, (_, t) in enumerate(regler))
                + ". Beräkna f(" + tal(v1) + ") och f(" + tal(v2) + ").")
    return uppgift("Delregler", 1, "Beräkna funktionsvärdena.",
                   [{"typ": "delregler", "namn": "f(x)", "rader": rader}], uppg_txt,
                   falt, stegs)


def mall_jamn_udda(rng):
    """Nivå 1: avgör om f är jämn, udda eller ingetdera genom att beräkna f(−x)."""
    typ = rng.choice(["jamn", "udda", "varken", "varken", "udda_brak", "jamn_brak"])
    nz = lambda lo, hi: R.slumpa_nollskilt(rng, lo, hi)   # noqa: E731
    brak_del = None
    if typ == "jamn":
        f = nz(-4, 4) * x ** 4 + nz(-6, 6) * x ** 2 + rng.randint(-5, 5) \
            if rng.random() < 0.5 else nz(-4, 4) * x ** 2 + nz(-9, 9)
    elif typ == "udda":
        f = nz(-4, 4) * x ** 3 + nz(-6, 6) * x
    elif typ == "varken":
        f = (nz(-3, 3) * x ** 2 + nz(-6, 6) * x if rng.random() < 0.5
             else nz(-3, 3) * x ** 3 + nz(-6, 6))
    else:
        c = rng.randint(1, 9)
        k = nz(-5, 5)
        t = k * x if typ == "udda_brak" else S(k)
        f = t / (x ** 2 + c)
        brak_del = (t, x ** 2 + S(c))
    fm = f.subs(x, -x)
    if simplify(fm - f) == 0:
        ratt = "jämn"
    elif simplify(fm + f) == 0:
        ratt = "udda"
    else:
        ratt = "varken jämn eller udda"
    if ratt == "varken jämn eller udda" and typ != "varken" or \
            ratt != "varken jämn eller udda" and typ == "varken":
        raise KontrollFel("fel typ av funktion")
    if brak_del:
        t, n = brak_del
        ttxt = poly(t)
        ftext_rad = ttxt + "/(" + poly(n) + ")"
        insatt = (poly_minus_x(t) if t.free_symbols else ttxt) + "/(" + poly_minus_x(n) + ")"
        forenklad = poly(-t if ratt == "udda" else t) + "/(" + poly(n) + ")"
        visning = [visa_text("f(x) ="), R.frac_del(ttxt, poly(n))]
    else:
        ftext_rad = poly(f)
        insatt = poly_minus_x(f)
        forenklad = poly(fm)
        visning = [visa_text("f(x) = " + poly(f))]
    if ratt == "jämn":
        jamfor = "Alltså är f(−x) = f(x) för alla x."
        svar = "f är jämn (grafen är symmetrisk i y-axeln)."
    elif ratt == "udda":
        minus_f = ("−(" + ftext_rad + ")") if not brak_del else MINUS + ftext_rad
        jamfor = "Alltså är f(−x) = " + minus_f + " = −f(x) för alla x."
        svar = "f är udda (grafen är symmetrisk i origo)."
    else:
        v = 1
        while f.subs(x, v) in (f.subs(x, -v), -f.subs(x, -v)):
            v += 1
        jamfor = ("f(−x) är varken lika med f(x) = " + ftext_rad + " eller med −f(x) = "
                  + poly(-f) + ". Ett exempel visar det: f(" + str(v) + ") = "
                  + tal(f.subs(x, v)) + " men f(" + MINUS + str(v) + ") = "
                  + tal(f.subs(x, -v)) + ".")
        svar = "f är varken jämn eller udda."
    stegs = [
        steg("Ledtråd", "Beräkna f(−x): ersätt varje x med (−x). Jämför sedan med f(x) "
             "och med −f(x)."),
        steg("Beräkna f(−x)", "f(−x) = " + insatt + " = " + forenklad),
        steg("Jämför", jamfor),
        steg("Svar", svar),
    ]
    alternativ = ["jämn", "udda", "varken jämn eller udda"]
    return uppgift("Jämn eller udda", 1, "Är funktionen jämn, udda eller ingetdera? "
                   "D_f = ℝ.", visning,
                   "f(x) = " + ftext_rad + ", x ∈ ℝ. Är f jämn, udda eller varken jämn eller "
                   "udda?", [falt_val("typ", "f är", alternativ, ratt)], stegs)


# Funktioner för sammansättning: (namn på typ, sympy-uttryck, D, textmall).
# Textmallen tar argumentets text och om argumentet är "enkelt" (x, ett tal).

def _lin(a, b):
    def text(u, enkel):
        if a == 1:
            k = u
        elif a == -1:
            k = MINUS + (u if enkel else "(" + u + ")")
        else:
            k = tal(a) + (u if enkel and u == "x" else "(" + u + ")")
        return k + (" + " + tal(b) if b > 0 else (" " + MINUS + " " + tal(-b) if b < 0 else ""))
    return ("lin", a * x + b, S.Reals, text)


def _kvad(c):
    def text(u, enkel):
        k = (u if enkel else "(" + u + ")") + SUP[2]
        return k + (" + " + tal(c) if c > 0 else (" " + MINUS + " " + tal(-c) if c < 0 else ""))
    return ("kvad", x ** 2 + c, S.Reals, text)


def _rot():
    return ("rot", sqrt(x), Interval(0, oo), lambda u, enkel: rot(u))


def _resultat_text(uttr):
    """Förenklat resultat som text."""
    e = expand(uttr)
    if e.is_polynomial(x):
        return poly(e)
    return None


def mall_sammansattning(rng):
    """Nivå 2: (f∘g)(x) och (g∘f)(x)."""
    nz = lambda lo, hi: R.slumpa_nollskilt(rng, lo, hi)   # noqa: E731
    # Inga par där den inre funktionen antar värden utanför den yttres
    # definitionsmängd (boken, anm. 7.3: då krävs en restriktion). Därför inte 1/x.
    typ = rng.choice(["kvad_lin", "kvad_lin", "lin_lin", "rot_kvad"])
    if typ == "kvad_lin":
        F, G = _kvad(rng.randint(-5, 5)), _lin(rng.choice([2, 3, -1, -2]), nz(-5, 5))
    elif typ == "lin_lin":
        F, G = _lin(rng.choice([2, 3, -2, 4]), nz(-6, 6)), _lin(rng.choice([2, 3, -1, 5]), nz(-6, 6))
    elif typ == "rot_kvad":
        F, G = _rot(), _kvad(rng.randint(1, 9))
    if rng.random() < 0.5:
        F, G = G, F
    _, f, Df, ftxt = F
    _, g, Dg, gtxt = G
    fg = f.subs(x, g)
    gf = g.subs(x, f)
    if simplify(fg - gf) == 0:
        raise KontrollFel("f∘g = g∘f, inte lärorikt")

    def del_steg(yttre_namn, inre_namn, ytxt, itxt, inre_uttr, res, D_inre):
        inre_text = itxt("x", True)
        insatt = ytxt(inre_text, False)
        resultat = _resultat_text(res)
        if resultat is None:
            # 1/x eller √x inblandat: skriv om för hand.
            if inre_namn == "f" and F[0] == "rot" or inre_namn == "g" and G[0] == "rot":
                resultat = poly(expand(res)) if expand(res).is_polynomial(x) else insatt
            else:
                resultat = insatt
        kedja = insatt if insatt == resultat else insatt + " = " + resultat
        ytext = ytxt("x", True)
        rad = ("(" + yttre_namn + "∘" + inre_namn + ")(x) = " + yttre_namn + "(" + inre_namn
               + "(x)). Här är " + inre_namn + " inre och " + yttre_namn + " yttre funktion. "
               "Ersätt varje x i " + yttre_namn + "(x) = " + ytext + " med " + inre_namn
               + "(x) = " + inre_text + ": " + yttre_namn + "(" + inre_text + ") = " + kedja)
        if D_inre != S.Reals:
            rad += (". Definitionsmängden är den inre funktionens: " + villkor_ord(D_inre)
                    + ".")
        return rad, resultat

    rad_fg, res_fg = del_steg("f", "g", ftxt, gtxt, g, fg, Dg)
    rad_gf, res_gf = del_steg("g", "f", gtxt, ftxt, f, gf, Df)

    def dtext(D):
        return "" if D == S.Reals else ", " + villkor_ord(D)

    f_def = "f(x) = " + ftxt("x", True) + dtext(Df)
    g_def = "g(x) = " + gtxt("x", True) + dtext(Dg)
    stegs = [
        steg("Ledtråd", "(f∘g)(x) = f(g(x)). Den inre funktionen beräknas först. Vilken är "
             "inre och vilken är yttre i (f∘g)(x)? Och i (g∘f)(x)?"),
        steg("(f∘g)(x)", rad_fg),
        steg("(g∘f)(x)", rad_gf),
        steg("Svar", "(f∘g)(x) = " + res_fg + " och (g∘f)(x) = " + res_gf
             + ". Ordningen spelar roll: f∘g ≠ g∘f."),
    ]
    p_fg = inre_punkter(Dg)
    p_gf = inre_punkter(Df)
    prod = f * g
    fel_fg = [(gf, "Det där är (g∘f)(x). I (f∘g)(x) = f(g(x)) är g den inre funktionen: "
               "sätt in g(x) i f."),
              (prod, "Det där är f(x)·g(x). Sammansättning är inte multiplikation: sätt in "
               "g(x) i stället för x i f(x).")]
    fel_gf = [(fg, "Det där är (f∘g)(x). I (g∘f)(x) = g(f(x)) är f den inre funktionen: "
               "sätt in f(x) i g."),
              (prod, "Det där är f(x)·g(x). Sammansättning är inte multiplikation: sätt in "
               "f(x) i stället för x i g(x).")]
    falt = [falt_uttryck("fg", "(f∘g)(x)", fg, p_fg, "t.ex. (2x-3)^2+1", fel_fg),
            falt_uttryck("gf", "(g∘f)(x)", gf, p_gf, "t.ex. 2(x^2+1)-3", fel_gf)]
    return uppgift("Sammansättning", 2, "Bestäm (f∘g)(x) och (g∘f)(x).",
                   [visa_text(f_def), visa_rad(), visa_text(g_def)],
                   f_def + " och " + g_def + ". Bestäm (f∘g)(x) och (g∘f)(x).", falt, stegs)


def _invers_falt(finv, Dinv, f, fel_extra=()):
    fel = [(1 / f, "Det där är 1/f(x). f⁻¹ betyder inversen, inte 1 delat med f.")]
    fel += list(fel_extra)
    return [falt_uttryck("finv", "f⁻¹(x)", finv, inre_punkter(Dinv), "t.ex. (x+3)/2",
                         fel, y_ok=True),
            falt_mangd("dinv", "Definitionsmängd " + D_INV, Dinv, vad="f⁻¹")]


def _kontrollera_invers(f, Df, finv, Dinv):
    for p in inre_punkter(Dinv):
        if simplify(f.subs(x, finv.subs(x, p)) - p) != 0:
            raise KontrollFel("f(f⁻¹(x)) ≠ x")
        if Df.contains(finv.subs(x, p)) != True:   # noqa: E712
            raise KontrollFel("f⁻¹ ger värden utanför D_f")
    for p in inre_punkter(Df):
        if simplify(finv.subs(x, f.subs(x, p)) - p) != 0:
            raise KontrollFel("f⁻¹(f(x)) ≠ x")


LEDTRAD_INV = ("Sätt y = f(x) och lös ut x som ett uttryck i y. Definitionsmängden för "
               "f⁻¹ är värdemängden för f.")


def mall_invers_lin(rng):
    """Nivå 2: invers till f(x) = ax + b, på ℝ eller på ett intervall."""
    a = rng.choice([2, 3, 4, 5, -2, -3, -1])
    b = R.slumpa_nollskilt(rng, -9, 9)
    f = a * x + b
    finv = (x - b) / a
    if rng.random() < 0.5:
        Df = S.Reals
        Vf = S.Reals
        dtxt = "x ∈ ℝ"
        vtxt = ("f är en rät linje med lutningen " + tal(a) + " ≠ 0, så den antar alla "
                "reella värden: V_f = ℝ.")
    else:
        p = rng.randint(-4, 2)
        q = p + rng.randint(2, 5)
        Df = Interval(p, q)
        fp, fq = f.subs(x, p), f.subs(x, q)
        Vf = Interval(min(fp, fq), max(fp, fq))
        dtxt = tal(p) + " ≤ x ≤ " + tal(q)
        riktning = "växande" if a > 0 else "avtagande"
        vtxt = ("f är en rät linje med lutningen " + tal(a) + ", alltså strängt " + riktning
                + ". Ändpunkterna: f(" + tal(p) + ") = " + tal(fp) + " och f(" + tal(q)
                + ") = " + tal(fq) + ". Alltså V_f = " + mangd_text(Vf) + ".")
    _kontrollera_invers(f, Df, finv, Vf)
    lös = ["y = " + poly(f), poly(a * x) + " = " + ("y" if b == 0 else
           "y " + ("+" if b < 0 else MINUS) + " " + tal(abs(b)))]
    yb = "y " + ("+" if b < 0 else MINUS) + " " + tal(abs(b))
    xb = "x " + ("+" if b < 0 else MINUS) + " " + tal(abs(b))
    if a == -1:
        lös.append("x = " + tal(b) + " " + MINUS + " y")
        svar_y = tal(b) + " " + MINUS + " y"
        svar_x = tal(b) + " " + MINUS + " x"
    else:
        lös.append("x = (" + yb + ")/" + (tal(a) if a > 0 else "(" + tal(a) + ")"))
        svar_y = "(" + yb + ")/" + (tal(a) if a > 0 else "(" + tal(a) + ")")
        svar_x = "(" + xb + ")/" + (tal(a) if a > 0 else "(" + tal(a) + ")")
    ftext = "f(x) = " + poly(f) + ", " + dtxt
    vy = villkor_ord(Vf).replace("x", "y") if Vf != S.Reals else "y ∈ ℝ"
    stegs = [
        steg("Ledtråd", LEDTRAD_INV),
        steg("Värdemängd", vtxt + " Då är D_f⁻¹ = V_f = " + mangd_text(Vf) + "."),
        steg("Lös ut x", " ⇔ ".join(lös)),
        steg("Inversen", "f⁻¹(y) = " + svar_y + ", " + vy
             + ". Byt namn på variabeln till x: f⁻¹(x) = " + svar_x + "."),
        steg("Svar", "f⁻¹(x) = " + svar_x + ", D_f⁻¹ = " + mangd_text(Vf) + "."),
    ]
    return uppgift("Invers, linjär", 2, "Bestäm inversen f⁻¹(x) och dess definitionsmängd.",
                   [visa_text(ftext)], ftext + ". Bestäm f⁻¹(x) och D_f⁻¹.",
                   _invers_falt(finv, Vf, f), stegs)


def mall_invers_kvad(rng):
    """Nivå 3: invers till f(x) = (x − h)² + c, x ≥ h (eller x ≤ h)."""
    h = rng.randint(-4, 4)
    c = rng.randint(-5, 5)
    hoger = rng.random() < 0.65
    f = (x - h) ** 2 + c
    Df = Interval(h, oo) if hoger else Interval(-oo, h)
    Vf = Interval(c, oo)
    tecken = 1 if hoger else -1
    finv = h + tecken * sqrt(x - c)
    _kontrollera_invers(f, Df, finv, Vf)
    kvadrat = "x" + SUP[2] if h == 0 else "(" + poly(x - h) + ")" + SUP[2]
    ctxt = "" if c == 0 else (" + " + tal(c) if c > 0 else " " + MINUS + " " + tal(-c))
    dtxt = "x " + ("≥" if hoger else "≤") + " " + tal(h)
    ftext = "f(x) = " + kvadrat + ctxt + ", " + dtxt
    xh = "x" if h == 0 else poly(x - h)
    y_c = "y" if c == 0 else poly(y - c).replace("x", "y") if False else (
        "y" if c == 0 else "y " + (MINUS if c > 0 else "+") + " " + tal(abs(c)))
    rot_y = rot(y_c) if y_c != "y" else "√y"
    rot_x = rot(y_c.replace("y", "x")) if y_c != "y" else "√x"
    pm = "+" if hoger else MINUS

    def inv_text(r):
        if h == 0:
            return r if hoger else MINUS + r
        return tal(h) + " " + pm + " " + r

    lös = ["y = " + kvadrat + ctxt, kvadrat + " = " + y_c, xh + " = ±" + rot_y]
    if h != 0:
        lös.append("x = " + tal(h) + " ± " + rot_y)
    if hoger:
        val = ("Eftersom x ≥ " + tal(h) + " är " + xh + " ≥ 0, så minustecknet är inte "
               "aktuellt: x = " + inv_text(rot_y) + ".")
    else:
        val = ("Eftersom x ≤ " + tal(h) + " är " + xh + " ≤ 0, så plustecknet är inte "
               "aktuellt: x = " + inv_text(rot_y) + ".")
    stegs = [
        steg("Ledtråd", LEDTRAD_INV + " Tänk på vilket tecken som gäller när du drar roten "
             "ur."),
        steg("Värdemängd", kvadrat + " ≥ 0, med likhet då x = " + tal(h) + ", och när x "
             "rör sig bort från " + tal(h) + " växer " + kvadrat + " obegränsat. Alltså V_f = "
             + mangd_text(Vf) + ", och f är injektiv på " + dtxt + ". D_f⁻¹ = V_f = "
             + mangd_text(Vf) + "."),
        steg("Lös ut x", " ⇔ ".join(lös)),
        steg("Välj tecken", val),
        steg("Inversen", "f⁻¹(y) = " + inv_text(rot_y) + ", y ≥ " + tal(c)
             + ". Byt namn på variabeln till x: f⁻¹(x) = " + inv_text(rot_x) + "."),
        steg("Svar", "f⁻¹(x) = " + inv_text(rot_x) + ", D_f⁻¹ = " + mangd_text(Vf) + "."),
    ]
    annan_gren = h - tecken * sqrt(x - c)
    fel = [(annan_gren, "Kontrollera tecknet framför roten. Vilka x tillhör D_f, och är "
            + xh + " då positivt eller negativt?")]
    return uppgift("Invers, andragrad", 3, "Bestäm inversen f⁻¹(x) och dess "
                   "definitionsmängd.", [visa_text(ftext)], ftext + ". Bestäm f⁻¹(x) och D_f⁻¹.",
                   _invers_falt(finv, Vf, f, fel), stegs)


def mall_invers_brak(rng):
    """Nivå 3: invers till f(x) = k/(x − h) + m, x > h."""
    k = rng.randint(1, 4)
    h = rng.randint(-4, 4)
    m = rng.randint(-4, 4)
    f = k / (x - h) + m
    Df = Interval.open(h, oo)
    Vf = Interval.open(m, oo)
    finv = h + k / (x - m)
    _kontrollera_invers(f, Df, finv, Vf)
    xh = poly(x - h)
    ym = "y" if m == 0 else "y " + (MINUS if m > 0 else "+") + " " + tal(abs(m))
    xm = ym.replace("y", "x")
    mtxt = "" if m == 0 else (" + " + tal(m) if m > 0 else " " + MINUS + " " + tal(-m))
    dtxt = "x > " + tal(h)
    ytxt_brak = str(k) + "/(" + xh + ")" if xh != "x" else str(k) + "/x"

    def inv_text(var):
        bas = str(k) + "/" + ("(" + (ym if var == "y" else xm) + ")"
                              if m != 0 else var)
        return bas if h == 0 else tal(h) + " + " + bas

    lös = ["y = " + ytxt_brak + mtxt]
    if m != 0:
        lös.append(ym + " = " + ytxt_brak)
    lös.append(xh + " = " + str(k) + "/" + ("(" + ym + ")" if m != 0 else "y"))
    if h != 0:
        lös.append("x = " + inv_text("y"))
    stegs = [
        steg("Ledtråd", LEDTRAD_INV),
        steg("Värdemängd", "För " + dtxt + " är " + xh + " > 0, och " + xh + " kan bli hur "
             "litet eller stort som helst. Då antar " + ytxt_brak + " alla positiva värden, "
             "så V_f = " + mangd_text(Vf) + ". D_f⁻¹ = V_f = " + mangd_text(Vf) + "."),
        steg("Lös ut x", " ⇔ ".join(lös)),
        steg("Inversen", "f⁻¹(y) = " + inv_text("y") + ", y > " + tal(m)
             + ". Byt namn på variabeln till x: f⁻¹(x) = " + inv_text("x") + "."),
        steg("Svar", "f⁻¹(x) = " + inv_text("x") + ", D_f⁻¹ = " + mangd_text(Vf) + "."),
    ]
    visning = [visa_text("f(x) ="), R.frac_del(str(k), xh),
               visa_text((mtxt.strip() + ", " if mtxt else ", ") + dtxt)]
    return uppgift("Invers, bråk", 3, "Bestäm inversen f⁻¹(x) och dess definitionsmängd.",
                   visning, "f(x) = " + ytxt_brak + mtxt + ", " + dtxt
                   + ". Bestäm f⁻¹(x) och D_f⁻¹.", _invers_falt(finv, Vf, f), stegs)


MALLAR = {
    "df_rot": mall_df_rot,
    "df_brak": mall_df_brak,
    "delregler": mall_delregler,
    "jamn_udda": mall_jamn_udda,
    "df_tva_villkor": mall_df_tva_villkor,
    "sammansattning": mall_sammansattning,
    "invers_lin": mall_invers_lin,
    "invers_kvad": mall_invers_kvad,
    "invers_brak": mall_invers_brak,
}

NIVAER = {
    1: ["df_rot", "df_brak", "delregler", "jamn_udda"],
    2: ["df_tva_villkor", "sammansattning", "invers_lin"],
    3: ["invers_kvad", "invers_brak"],
}


def generera(mall=None, niva=None, seed=None, forsok=50):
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

_N = r"[+-]?\d+(?:\.\d+)?(?:/\d+)?"


def _tal(s):
    s = s.lstrip("+")
    if "/" in s:
        a, b = s.split("/")
        return Rational(a) / Rational(b)
    return Rational(s)


def _norm(text):
    t = (text.replace(MINUS, "-").replace("≥", ">=").replace("≤", "<=")
         .replace("≠", "!=").replace("=/=", "!=").replace("<>", "!=")
         .replace("=>", ">=").replace("=<", "<=").replace("∞", "oo").replace("X", "x"))
    t = re.sub(r"\b(inf|infinity|oändligheten)\b", "oo", t, flags=re.I)
    t = t.strip()
    # "D_f = ...", "Df: ...", "D_f⁻¹ = ...", "V_f = ..."
    t = re.sub(r"^\s*[DV]\s*_?\s*[a-z]?\s*(⁻¹|\^?\(?-1\)?)?\s*[=:]\s*", "", t)
    return t


def _ett_villkor(d):
    d = d.replace(" ", "")
    if re.fullmatch(r"x(∈|i)(ℝ|R)|allax|allareellatal", d):
        return S.Reals
    m = re.fullmatch(r"x!=(±|\+-|\+/-)(" + _N + ")", d)
    if m:
        v = _tal(m.group(2))
        return S.Reals - FiniteSet(v, -v)
    m = re.fullmatch(r"(" + _N + ")(<=|<)x(<=|<)(" + _N + ")", d)
    if m:
        return Interval(_tal(m.group(1)), _tal(m.group(4)), m.group(2) == "<",
                        m.group(3) == "<")
    m = re.fullmatch(r"x(>=|>|<=|<|!=)(" + _N + ")", d)
    if not m:
        m2 = re.fullmatch(r"(" + _N + ")(>=|>|<=|<)x", d)
        if not m2:
            raise ValueError("okänt villkor: " + d)
        op = {">=": "<=", ">": "<", "<=": ">=", "<": ">"}[m2.group(2)]
        v = _tal(m2.group(1))
    else:
        op, v = m.group(1), _tal(m.group(2))
    return {">=": Interval(v, oo), ">": Interval.open(v, oo), "<=": Interval(-oo, v),
            "<": Interval.open(-oo, v), "!=": S.Reals - FiniteSet(v)}[op]


_INTERVALL = re.compile(r"([\[\]\(])(-oo|" + _N + r"),(\+?oo|" + _N + r")([\[\]\)])")


def tolka_mangd(text):
    """Läs en mängd skriven som intervall ([1,oo[, ]-oo,2[ U ]2,oo[), som villkor
    (x >= 1, x != 2) eller som R / ℝ / R\\{2}."""
    t = _norm(text)
    if not t:
        raise ValueError("tomt")
    if "x" in t:
        t = re.sub(r"(\d),(\d)", r"\1.\2", t)   # decimalkomma i villkor
        delar = [d for d in re.split(r",|;|\boch\b|&", t) if d.strip()]
        M = S.Reals
        for d in delar:
            M = M.intersect(_ett_villkor(d))
        return M
    t = t.replace(" ", "")
    m = re.fullmatch(r"(ℝ|R)(?:\\\{(.*)\})?", t)
    if m:
        if not m.group(2):
            return S.Reals
        return S.Reals - FiniteSet(*[_tal(v) for v in m.group(2).split(";" if ";" in
                                                                       m.group(2) else ",")])
    M = S.EmptySet
    rest = t
    for vh, a, b, hh in _INTERVALL.findall(t):
        a_ = -oo if a == "-oo" else _tal(a)
        b_ = oo if b.lstrip("+") == "oo" else _tal(b)
        if not a_ < b_:
            raise ValueError("vänstra ändpunkten måste vara minst")
        M = M.union(Interval(a_, b_, vh != "[" or a_ == -oo, hh != "]" or b_ == oo))
    rest = _INTERVALL.sub("", t)
    if re.sub(r"∪|U|u|och", "", rest) or M == S.EmptySet:
        raise ValueError("kunde inte läsa intervallen")
    return M


def tolka_uttryck(text):
    t = (text.replace(MINUS, "-").replace("·", "*").replace("²", "^2").replace("³", "^3")
         .replace("⁴", "^4").replace("X", "x").replace("Y", "y").strip())
    if t.count("=") == 1:          # "f⁻¹(x) = ..." eller "(f∘g)(x) = ..."
        t = t.split("=")[1]
    t = re.sub(r"(\d),(\d)", r"\1.\2", t)
    t = re.sub(r"√\s*\(", "sqrt(", t)
    t = re.sub(r"√\s*([a-z0-9]+)", r"sqrt(\1)", t)
    if not t.strip():
        raise ValueError("tomt")
    u = parse_expr(t, local_dict={"x": x, "y": y, "sqrt": sqrt}, transformations=R._TRANSF)
    if u.free_symbols - {x, y}:
        raise ValueError("okänd variabel")
    return u


# ------------------------------------------------------------- rätta svar

def _lika(a, b, punkter):
    d = a - b
    try:
        if simplify(d) == 0:
            return True
    except Exception:
        pass
    if not punkter:
        return False
    try:
        return all(simplify(d.subs(x, p)) == 0 for p in punkter)
    except Exception:
        return False


def _exempel(M):
    """Ett enkelt tal i mängden M (för ledtrådar)."""
    if isinstance(M, FiniteSet):
        return min(M.args)
    kand = sorted({Rational(k) for k in range(-30, 31)} | {Rational(k, 2) for k in range(-61, 62)},
                  key=lambda v: (not v.is_integer, abs(v)))
    for p in kand:
        if M.contains(p) == True:   # noqa: E712
            return p
    return None


def ratta_mangd(k, text):
    if R.UNGEFAR in text:
        return {"status": "tolkningsfel", "meddelande": "Använd exakta värden, inte ≈."}
    if re.search(r"(?<![!<>=/])=(?![=/<>])", _norm(text)):
        return {"status": "tolkningsfel",
                "meddelande": "Du har skrivit =. Ange en mängd: ett intervall som [3,oo[ "
                              "eller villkor som x >= 3, x != 5."}
    try:
        elev = tolka_mangd(text)
    except Exception:
        return {"status": "tolkningsfel",
                "meddelande": "Jag kunde inte läsa mängden. Skriv t.ex. [3,oo[ eller "
                              "]-oo,2[ U ]2,oo[, eller villkor som x >= 3, x != 5."}
    facit = sympify(k["mangd"])
    vad = k.get("vad", "funktionen")
    extra = elev - facit
    saknas = facit - elev
    if extra == S.EmptySet and saknas == S.EmptySet:
        return {"status": "ratt", "meddelande": "Rätt!"}
    if isinstance(extra, (FiniteSet, type(S.EmptySet))) and \
            isinstance(saknas, (FiniteSet, type(S.EmptySet))):
        delar = []
        if extra != S.EmptySet:
            delar.append("x = " + ", ".join(tal(v) for v in sorted(extra)) + " ska inte vara med")
        if saknas != S.EmptySet:
            delar.append("x = " + ", ".join(tal(v) for v in sorted(saknas)) + " ska vara med")
        return {"status": "fel",
                "meddelande": "Nästan: " + " och ".join(delar) + ". Kontrollera "
                              "ändpunkterna. I boken betyder [a eller b] att ändpunkten är "
                              "med, och ]a eller b[ att den inte är med."}
    if extra != S.EmptySet:
        p = _exempel(extra)
        return {"status": "fel",
                "meddelande": "Din mängd innehåller x-värden där " + vad + " inte är "
                              "definierad, t.ex. x = " + tal(p) + ". Sätt in det och se vad "
                              "som händer."}
    p = _exempel(saknas)
    return {"status": "fel",
            "meddelande": "Det saknas x-värden: " + vad + " är definierad även för t.ex. x = "
                          + tal(p) + "."}


def ratta_uttryck(k, text):
    if R.UNGEFAR in text:
        return {"status": "tolkningsfel", "meddelande": "Svaret ska vara exakt, utan ≈."}
    try:
        elev = tolka_uttryck(text)
    except Exception:
        return {"status": "tolkningsfel",
                "meddelande": "Jag kunde inte läsa svaret. Skriv t.ex. (x+3)/2, x^2+1 eller "
                              "sqrt(x-1). Använd ^ för upphöjt."}
    notis = ""
    if y in elev.free_symbols:
        if not k.get("y_ok") or x in elev.free_symbols:
            return {"status": "tolkningsfel", "meddelande": "Använd variabeln x i svaret."}
        elev = elev.subs(y, x)
        notis = " Boken byter till sist namn på variabeln: skriv svaret med x."
    facit = sympify(k["uttryck"])
    punkter = [Rational(p) for p in k["punkter"]]
    if _lika(elev, facit, punkter):
        return {"status": "ratt", "meddelande": "Rätt!" + notis}
    for u, medd in k.get("fel", []):
        if _lika(elev, sympify(u), punkter):
            return {"status": "fel", "meddelande": medd}
    return {"status": "fel",
            "meddelande": "Inte rätt. Kontrollera genom att sätta in ett x-värde, t.ex. x = "
                          + (tal(punkter[0]) if punkter else "1") + ". Öppna nästa steg om du "
                          "vill ha hjälp." + (R.EXAKT_TIPS if R.DECIMAL.search(text) else "")}


def ratta_tal(k, text):
    if R.UNGEFAR in text:
        return {"status": "tolkningsfel", "meddelande": "Svaret ska vara exakt, utan ≈."}
    try:
        elev = tolka_uttryck(text)
        if elev.free_symbols:
            raise ValueError
    except Exception:
        return {"status": "tolkningsfel", "meddelande": "Skriv ett tal, t.ex. 3, -2 eller 1/2."}
    if simplify(elev - sympify(k["varde"])) == 0:
        return {"status": "ratt", "meddelande": "Rätt!"}
    return {"status": "fel",
            "meddelande": "Inte rätt. Vilket intervall ligger x-värdet i? Kontrollera < och ≤ "
                          "vid gränserna." + (R.EXAKT_TIPS if R.DECIMAL.search(text) else "")}


def ratta_val(k, text):
    if text == k["ratt"]:
        return {"status": "ratt", "meddelande": "Rätt!"}
    return {"status": "fel",
            "meddelande": "Inte rätt. Beräkna f(−x) och jämför med f(x) och −f(x)."}


RATTARE = {"mangd": ratta_mangd, "uttryck": ratta_uttryck, "tal": ratta_tal, "val": ratta_val}


# --------------------------------------------------- gränssnitt mot webbsidan

def info_json():
    return json.dumps(KAPITEL, ensure_ascii=False)


def generera_json(mall=None, niva=None):
    return json.dumps(generera(mall=mall or None, niva=int(niva) if niva else None),
                      ensure_ascii=False)


def ratta(u, svar):
    """u: uppgiften (dict), svar: {fält-id: text}. Returnerar {fält-id: resultat}."""
    ut = {}
    for f in u["falt"]:
        text = (svar.get(f["id"]) or "").strip()
        if not text:
            ut[f["id"]] = {"status": "tomt", "meddelande": ""}
            continue
        k = u["facit"][f["id"]]
        ut[f["id"]] = RATTARE[k["typ"]](k, text)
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
