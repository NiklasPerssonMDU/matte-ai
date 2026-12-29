"""Uppgiftsmallar: kapitel 9, Gränsvärden.

Bygger på kursbokens kapitel 9 (sammanfattat i metoder/kap09_gransvarden.md):
gränsvärden då x → ±∞ (bryt ut den dominerande termen, konjugat), då x → a
(insättning, faktorisering vid "0/0"), ensidiga gränsvärden, jämförelse av tillväxt
(Sats 9.3) och bokens standardgränsvärden (9.19)–(9.25) med omskrivning och
variabelbyte. Varje mall skriver lösningen med bokens metod och kontrollerar facit
med SymPy.

Inga derivator och ingen l'Hôpital: de kommer i kapitel 10, och kursen använder
inte l'Hôpital. Andragradsuttryck faktoriseras med kvadratkomplettering.

Körs både lokalt (python3 kap09.py) och i webbläsaren via Pyodide.
"""

import json
import random
import re

from sympy import (E, Rational, S, atan, cos, degree, exp, expand, limit, log, oo, pi,
                   simplify, sin, sqrt, srepr, sympify)

import kap07 as K7
import kap08 as K8
import rationella as R
from rationella import MINUS, KontrollFel, poly, steg, tal, x

KAPITEL = {
    "id": "kap09",
    "namn": "Kapitel 9 – Gränsvärden",
    "prompt": "kap09_gransvarden.md",
    "nivaer": {
        "1": "1 – insättning, faktorisering, rationella funktioner då x → ∞",
        "2": "2 – konjugat, standardgränsvärden, ensidiga gränsvärden",
        "3": "3 – tillväxt, variabelbyte, flera omskrivningar",
    },
}

SAKNAS = "saknas"
INF = "∞"


# ---------------------------------------------------------------- formatering

def sup(n):
    return K8.sup(n)


def xpot(n):
    """x, x², x³ ..."""
    return "x" + (sup(n) if n > 1 else "")


def ax_text(a, var="x"):
    """3x, x, −x, −2x."""
    a = Rational(a)
    if a == 1:
        return var
    if a == -1:
        return MINUS + var
    return tal(a) + var


def vtext(v):
    """Ett gränsvärde som text: 3/2, ln(3)/2, 1 + π/4, e⁶, ∞, −∞."""
    if v == SAKNAS:
        return "saknas"
    v = S(v)
    if v == oo:
        return INF
    if v == -oo:
        return MINUS + INF
    if v.is_Rational:
        return tal(v)
    if v.func == exp or (v.is_Pow and v.base == E):
        e_ = v.args[0] if v.func == exp else v.exp
        return "e" + (sup(e_) if S(e_).is_integer else "^(" + vtext(e_) + ")")
    t = str(v)
    t = t.replace("log(", "ln(").replace("pi", "π").replace("**", "^").replace("*", "")
    t = re.sub(r"sqrt\((\d+)\)", r"√\1", t).replace("sqrt(", "√(")
    t = t.replace("-", MINUS)
    return t


def asc(e):
    """Uttryck som läsbar text för uppgiftstexten: (4x + 1)/(x^2 - 4)."""
    t = str(e).replace("**", "^").replace("*", "").replace("exp(", "e^(").replace("log(", "ln(")
    return t


def kvot_text(n, d):
    """n/d med parentes kring negativ nämnare: −5/(−4)."""
    dt = vtext(d)
    return vtext(n) + "/" + ("(" + dt + ")" if S(d) < 0 else dt)


def faktorisera_text(b, c):
    """x² + bx + c faktoriserat: konjugatregeln om b = 0, annars kvadratkomplettering."""
    p = x ** 2 + b * x + c
    if b == 0:
        rt = sqrt(-c)
        return (poly(p) + " = (x " + MINUS + " " + vtext(rt) + ")(x + " + vtext(rt)
                + ") (konjugatregeln)")
    kk, _, _ = R.kvadratkomplettera(b, c)
    return kk[0] + " = " + kk[1].split(" = ", 1)[1]


def svar_steg(v):
    return steg("Svar", "Gränsvärdet är " + vtext(v) + ".")


def punkt_text(a, dir_=None):
    """Gränspunkten i texten: 0, 2, ∞, −∞, 2⁺, 2⁻."""
    if a == oo:
        return INF
    if a == -oo:
        return MINUS + INF
    t = vtext(a)
    if dir_ == "+":
        t += "⁺"
    elif dir_ == "-":
        t += "⁻"
    return t


def punkt_ascii(a, dir_=None):
    if a == oo:
        return "oo"
    if a == -oo:
        return "-oo"
    return str(a) + ({"+": "+", "-": "-"}.get(dir_, "") if dir_ else "")


def visa_lim(a, dir_=None):
    return {"typ": "lim", "under": "x → " + punkt_text(a, dir_)}


def lim_text(a, dir_=None):
    return "lim_{x→" + punkt_text(a, dir_) + "}"


def bryt_ut_text(p, n):
    """p skrivet som xⁿ(…), t.ex. x²(3 + 1/x − 2/x²)."""
    termer = sorted(expand(p).as_coefficients_dict().items(),
                    key=lambda mc: -(0 if mc[0] == 1 else int(degree(mc[0], x))))
    s = ""
    for i, (mon, c) in enumerate(termer):
        k = 0 if mon == 1 else int(degree(mon, x))
        d = n - k
        t = tal(abs(c)) + ("/" + xpot(d) if d else "")
        if i == 0:
            s += (MINUS if c < 0 else "") + t
        else:
            s += (" " + MINUS + " " if c < 0 else " + ") + t
    return (xpot(n) if n > 0 else "") + "(" + s + ")"


# ------------------------------------------------------------------- fälttyper

TIPS_GRANS = ("Svara exakt, t.ex. 3/2, ln(3)/2 eller e^6. Skriv oo för ∞ och -oo för −∞. "
              "Skriv saknas om gränsvärdet inte existerar.")


def falt_grans(fid, etikett, v, fel=()):
    return ({"id": fid, "etikett": etikett, "typ": "text",
             "platshallare": "t.ex. 3/2, oo eller saknas", "tips": TIPS_GRANS},
            {"typ": "grans", "varde": SAKNAS if v == SAKNAS else srepr(S(v)),
             "fel": [[srepr(S(u)), m] for u, m in fel if S(u) != S(v)]})


def uppgift(mall, niva, visning, uppgift_text, falt, stegs,
            instruktion="Beräkna gränsvärdet."):
    return K7.uppgift(mall, niva, instruktion, visning, uppgift_text, falt, stegs)


def kontrollera_grans(f, a, v, dir_=None):
    """Facit v måste stämma med SymPy:s gränsvärde."""
    if a in (oo, -oo):
        L = limit(f, x, a)
    else:
        L = limit(f, x, a, dir=dir_ or "+-")
    if v in (oo, -oo) or L in (oo, -oo):
        if L != v:
            raise KontrollFel("gränsvärdet stämmer inte")
        return
    if simplify(L - v) != 0:
        raise KontrollFel("gränsvärdet stämmer inte")


# ---------------------------------------------------------------- nivå 1

def _slump_poly(rng, n, ledande=None):
    """Polynom av grad n med små heltal och minst en lägre term."""
    while True:
        a = ledande if ledande is not None else R.slumpa_nollskilt(rng, -5, 5)
        p = a * x ** n + sum(rng.randint(-6, 6) * x ** k for k in range(n))
        if expand(p - a * x ** n) != 0:
            return expand(p)


def mall_rat_oo(rng):
    """Nivå 1: p(x)/q(x) då x → ±∞, bryt ut den dominerande termen."""
    dn = rng.choice([1, 2, 2, 3])
    r = rng.random()
    dd = dn if r < 0.5 else (dn + 1 if r < 0.75 else max(1, dn - 1))
    if dd == dn and r >= 0.5:
        raise KontrollFel("samma grad, välj om")
    a = R.slumpa_nollskilt(rng, -5, 5)
    d = rng.choice([1, 2, 3, 4, 5, -1, -2])
    P = _slump_poly(rng, dn, a)
    Q = _slump_poly(rng, dd, d)
    a_ = rng.choice([oo, oo, -oo])
    f = P / Q
    k = dn - dd
    if k == 0:
        v = Rational(a, d)
    elif k < 0:
        v = S(0)
    else:
        tecken = (1 if a_ == oo or k % 2 == 0 else -1) * (1 if Rational(a, d) > 0 else -1)
        v = oo if tecken > 0 else -oo
    kontrollera_grans(f, a_, v)
    pt, qt = poly(P), poly(Q)
    pk, qk = bryt_ut_text(P, dn)[len(xpot(dn)):], bryt_ut_text(Q, dd)[len(xpot(dd)):]
    if k == 0:
        forkortat = pk + "/" + qk
    elif k > 0:
        forkortat = xpot(k) + " · " + pk + "/" + qk
    else:
        forkortat = pk + "/(" + xpot(-k) + qk + ")"
    gr = "då x → " + punkt_text(a_) + " går 1/x, 1/x², … mot 0"
    if k == 0:
        slut = ("Parenteserna går mot " + tal(a) + " respektive " + tal(d)
                + ", så gränsvärdet är " + tal(a) + "/" + tal(d) + " = " + vtext(v) + ".")
    elif k < 0:
        slut = ("Parenteserna går mot " + tal(a) + " respektive " + tal(d) + ", medan "
                + xpot(-k) + " i nämnaren växer obegränsat (formellt \"C/∞\" = 0). "
                "Gränsvärdet är 0.")
    else:
        slut = (xpot(k) + " går mot " + ("∞" if (a_ == oo or k % 2 == 0) else MINUS + "∞")
                + " och kvoten av parenteserna mot " + tal(Rational(a, d))
                + ". Formellt \"∞ · C\" ger gränsvärdet " + vtext(v) + ".")
    stegs = [
        steg("Ledtråd", "Insättning ger en farlig typ (\"∞/∞\"). Bryt ut den dominerande "
                        "termen, dvs. den högsta potensen av x, i täljaren och i nämnaren."),
        steg("Bryt ut", pt + " = " + bryt_ut_text(P, dn) + " och " + qt + " = "
             + bryt_ut_text(Q, dd) + "."),
        steg("Förkorta", "Kvoten blir " + forkortat + "."),
        steg("Gränsvärdet", gr[0].upper() + gr[1:] + ". " + slut),
        svar_steg(v),
    ]
    ut = "Beräkna " + lim_text(a_) + " (" + asc(P) + ")/(" \
         + asc(Q) + ")."
    fel = [(Rational(a, d), "Gradtalen i täljare och nämnare är olika. Jämför vilken "
                            "potens som dominerar.")] if k != 0 else []
    if k == 0:
        fel.append((S(0), "Täljare och nämnare har samma grad, så kvoten går inte mot 0. "
                          "Bryt ut den högsta potensen."))
    return uppgift("Gränsvärde då x → ±∞", 1, [visa_lim(a_), R.frac_del(pt, qt)], ut,
                   [falt_grans("svar", "Gränsvärdet", v, fel)], stegs)


def mall_insattning(rng):
    """Nivå 1: kontinuerlig funktion, gränsvärdet fås genom insättning."""
    typ = rng.choice(["rat", "rat", "ln", "arctan", "sin"])
    if typ == "rat":
        while True:
            a = rng.randint(-4, 4)
            P = _slump_poly(rng, rng.choice([1, 2]))
            Q = _slump_poly(rng, rng.choice([1, 2]), rng.choice([1, 2, -1]))
            if Q.subs(x, a) != 0 and P.subs(x, a) != 0:
                break
        f = P / Q
        visning = [R.frac_del(poly(P), poly(Q))]
        ascii_ = "(" + asc(P) + ")/(" + asc(Q) + ")"
        insatt = ("Täljaren blir " + tal(P.subs(x, a)) + " och nämnaren "
                  + tal(Q.subs(x, a)) + ": " + kvot_text(P.subs(x, a), Q.subs(x, a)))
    elif typ == "ln":
        a = rng.choice([1, 2, 3, 4])
        f = log(1 + x) / x
        visning = [R.frac_del("ln(1 + x)", "x")]
        ascii_ = "ln(1+x)/x"
        insatt = "ln(1 + " + str(a) + ")/" + str(a)
    elif typ == "arctan":
        a = rng.choice([1, 3])
        f = 1 / sqrt(x) + atan(x)
        visning = [R.frac_del("1", "√x"), visa_text(" + arctan x")]
        ascii_ = "1/sqrt(x) + arctan(x)"
        insatt = "1/√" + str(a) + " + arctan " + ("1" if a == 1 else "√3")
        a = S(a)
    else:
        a = rng.choice([pi / 2, pi / 6])
        f = sin(x) / x
        visning = [R.frac_del("sin x", "x")]
        ascii_ = "sin(x)/x"
        insatt = "sin(" + vtext(a) + ")/(" + vtext(a) + ")"
    a = S(a)
    v = simplify(f.subs(x, a))
    kontrollera_grans(f, a, v)
    stegs = [
        steg("Ledtråd", "Pröva först att sätta in x = " + vtext(a) + " direkt. Är uttrycket "
                        "definierat där?"),
        steg("Kontinuitet", "Funktionen är uppbyggd av elementära funktioner och är "
                            "definierad i x = " + vtext(a) + ", så den är kontinuerlig där. "
                            "Gränsvärdet fås då genom insättning."),
        steg("Insättning", insatt + " = " + vtext(v) + "."),
        svar_steg(v),
    ]
    return uppgift("Gränsvärde genom insättning", 1, [visa_lim(a)] + visning,
                   "Beräkna " + lim_text(a) + " " + ascii_ + ".",
                   [falt_grans("svar", "Gränsvärdet", v)], stegs)


def visa_text(t):
    return {"typ": "text", "text": t}


def mall_faktor(rng):
    """Nivå 1: "0/0" då x → a för en kvot av polynom; faktorisera och förkorta."""
    a = R.slumpa_nollskilt(rng, -5, 5)
    r1 = rng.randint(-6, 6)
    r2 = rng.randint(-6, 6)
    if len({a, r1, r2}) < 3:
        raise KontrollFel("rötterna måste vara olika")
    variant = rng.choice(["kk", "kk", "lk", "kl"])
    N = expand((x - a) * (x - r1)) if variant != "lk" else x - a
    D = expand((x - a) * (x - r2)) if variant != "kl" else x - a
    f = N / D
    kvar_n = (x - r1) if variant != "lk" else S(1)
    kvar_d = (x - r2) if variant != "kl" else S(1)
    v = Rational(kvar_n.subs(x, a), kvar_d.subs(x, a))
    kontrollera_grans(f, a, v)
    rader = []
    for p in (N, D):
        if R.degree(p, x) == 2:
            b, c = int(p.coeff(x, 1)), int(p.coeff(x, 0))
            if b == 0:
                rt = sqrt(-c)
                rader.append(poly(p) + " = (x " + MINUS + " " + vtext(rt) + ")(x + " + vtext(rt)
                             + ") (konjugatregeln)")
            else:
                kk, f1, f2 = R.kvadratkomplettera(b, c)
                rader.append(kk[0] + " = " + kk[1].split(" = ", 1)[1])
    fa = R.par(x - a)
    t_kvar = "" if variant == "lk" else R.par(kvar_n)
    n_kvar = "" if variant == "kl" else R.par(kvar_d)
    forkort = ((fa + t_kvar) + " / (" + fa + n_kvar + ") = "
               + (t_kvar if t_kvar else "1") + ("/" + n_kvar if n_kvar else "")
               + " för x ≠ " + tal(a))
    stegs = [
        steg("Ledtråd", "Sätt in x = " + tal(a) + ". Får du \"0/0\" är x = " + tal(a)
             + " ett nollställe till både täljaren och nämnaren, och då innehåller båda "
               "faktorn " + fa + "."),
        steg("Insättning", "Täljaren och nämnaren blir båda 0 för x = " + tal(a)
             + ", alltså \"0/0\"."),
        steg("Faktorisera", "; ".join(rader) + "."),
        steg("Förkorta", forkort + "."),
        steg("Gränsvärdet", "Nu går det att sätta in x = " + tal(a) + ": "
             + kvot_text(kvar_n.subs(x, a), kvar_d.subs(x, a)) + " = "
             + vtext(v) + "."),
        svar_steg(v),
    ]
    ut = "Beräkna " + lim_text(a) + " (" + asc(N) + ")/(" \
         + asc(D) + ")."
    return uppgift("Gränsvärde \"0/0\", faktorisering", 1,
                   [visa_lim(a), R.frac_del(poly(N), poly(D))], ut,
                   [falt_grans("svar", "Gränsvärdet", v,
                               [(S(0), "Insättning ger \"0/0\", inte 0. Faktorisera och "
                                       "förkorta först.")])], stegs)


# ---------------------------------------------------------------- nivå 2

def mall_konjugat(rng):
    """Nivå 2: förläng med konjugatuttrycket, "∞ − ∞" eller "0/0"."""
    if rng.random() < 0.5:
        b = R.slumpa_nollskilt(rng, -8, 8)
        c = rng.randint(-5, 5)
        g = x ** 2 + b * x + c
        f = sqrt(g) - x
        v = Rational(b, 2)
        kontrollera_grans(f, oo, v)
        rt = "√(" + poly(g) + ")"
        lin = poly(b * x + c)
        stegs = [
            steg("Ledtråd", "Insättning ger \"∞ − ∞\". Förläng med konjugatuttrycket "
                            + rt + " + x."),
            steg("Förläng", rt + " " + MINUS + " x = ((" + poly(g) + ") " + MINUS
                 + " x²)/(" + rt + " + x) = (" + lin + ")/(" + rt + " + x)."),
            steg("Bryt ut", "Nu är det \"∞/∞\". Bryt ut x i täljare och nämnare. För x > 0 är "
                 + rt + " = x√(" + bryt_ut_text(g, 2)[2:].strip("()") + "), så kvoten blir ("
                 + bryt_ut_text(b * x + c, 1)[1:].strip("()") + ")/(√("
                 + bryt_ut_text(g, 2)[2:].strip("()") + ") + 1)."),
            steg("Gränsvärdet", "Då x → ∞ går 1/x och 1/x² mot 0, så gränsvärdet blir "
                 + tal(b) + "/(1 + 1) = " + vtext(v) + "."),
            svar_steg(v),
        ]
        visning = [visa_lim(oo), visa_text("(" + rt + " " + MINUS + " x)")]
        ut = "Beräkna " + lim_text(oo) + " (sqrt(" + asc(g) + ") - x)."
        a_ = oo
    else:
        a = rng.choice([1, 2, 3, 4, 5])
        m = R.slumpa_nollskilt(rng, -4, 4)
        n = rng.choice([1, 2, 3])
        g = m * x + a ** 2
        f = (sqrt(g) - a) / (n * x)
        v = Rational(m, 2 * a * n)
        kontrollera_grans(f, 0, v)
        rt = "√(" + poly(g) + ")"
        nx = ax_text(n)
        stegs = [
            steg("Ledtråd", "Insättning ger \"0/0\". Förläng med konjugatuttrycket " + rt
                 + " + " + str(a) + "."),
            steg("Förläng", "(" + rt + " " + MINUS + " " + str(a) + ")/(" + nx + ") = (("
                 + poly(g) + ") " + MINUS + " " + str(a * a) + ")/(" + nx + "(" + rt + " + "
                 + str(a) + ")) = " + ax_text(m) + "/(" + nx + "(" + rt + " + " + str(a)
                 + "))."),
            steg("Förkorta", "Förkorta med x: " + tal(m) + "/(" + str(n) + "(" + rt + " + "
                 + str(a) + "))."),
            steg("Gränsvärdet", "Nu går det att sätta in x = 0: " + tal(m) + "/(" + str(n)
                 + "(" + str(a) + " + " + str(a) + ")) = " + vtext(v) + "."),
            svar_steg(v),
        ]
        visning = [visa_lim(0), R.frac_del(rt + " " + MINUS + " " + str(a), nx)]
        ut = ("Beräkna " + lim_text(0) + " (sqrt(" + asc(g) + ") - "
              + str(a) + ")/(" + str(n) + "x).")
        a_ = 0
    return uppgift("Konjugatuttryck", 2, visning, ut,
                   [falt_grans("svar", "Gränsvärdet", v)], stegs)


STD = {
    "sin": ("sin {t}", "sin t/t → 1 då t → 0", lambda u: sin(u), "sin({a})"),
    "exp": ("(e^{t} − 1)", "(eᵗ − 1)/t → 1 då t → 0", lambda u: exp(u) - 1, "(e^({a})-1)"),
    "ln": ("ln(1 + {t})", "ln(1 + t)/t → 1 då t → 0", lambda u: log(1 + u), "ln(1+{a})"),
}


def _std_text(typ, a):
    t = ax_text(a)
    return STD[typ][0].replace("{t}", t if typ != "exp" else "{" + t + "}") \
        .replace("e^{" + t + "}", "e^(" + t + ")") if typ == "exp" else \
        STD[typ][0].replace("{t}", t)


def mall_standard(rng):
    """Nivå 2: skriv om till ett standardgränsvärde (9.22)–(9.24) då x → 0."""
    a = rng.randint(1, 5)
    b = rng.randint(1, 5)
    if a == b:
        raise KontrollFel("välj olika koefficienter")
    variant = rng.choice(["en", "en", "en", "tva"])
    v = Rational(a, b)
    if variant == "en":
        typ = rng.choice(["sin", "exp", "ln"])
        T = STD[typ][2](a * x)
        f = T / (b * x)
        tt = _std_text(typ, a)
        nt = ax_text(b)
        visning = [visa_lim(0), R.frac_del(tt, nt)]
        ascii_ = STD[typ][3].replace("{a}", ax_text(a)) + "/(" + ax_text(b) + ")"
        skriv_om = (tt + "/(" + nt + ") = " + tal(v) + " · " + tt + "/(" + ax_text(a) + ")")
        gv = ("Då x → 0 går t = " + ax_text(a) + " → 0, och standardgränsvärdet "
              + STD[typ][1] + " ger " + tal(v) + " · 1 = " + vtext(v) + ".")
        ledtrad = ("Insättning ger \"0/0\". Vilket standardgränsvärde liknar uttrycket? "
                   "Se till att samma uttryck i x, här " + ax_text(a)
                   + ", står både i funktionen och i nämnaren.")
    else:
        t1, t2 = rng.choice([("sin", "sin"), ("ln", "ln"), ("exp", "sin"), ("exp", "ln"),
                             ("ln", "sin")])
        T1, T2 = STD[t1][2](a * x), STD[t2][2](b * x)
        f = T1 / T2
        s1, s2 = _std_text(t1, a), _std_text(t2, b)
        visning = [visa_lim(0), R.frac_del(s1, s2)]
        ascii_ = (STD[t1][3].replace("{a}", ax_text(a)) + "/"
                  + STD[t2][3].replace("{a}", ax_text(b)))
        skriv_om = (s1 + "/" + s2 + " = " + s1 + "/(" + ax_text(a) + ") · (" + ax_text(b)
                    + ")/" + s2 + " · " + tal(v))
        gv = ("Då x → 0 går " + ax_text(a) + " och " + ax_text(b) + " mot 0. Med "
              + STD[t1][1] + (" och " + STD[t2][1] if t2 != t1 else "")
              + " går båda kvoterna mot 1, så gränsvärdet blir 1 · 1 · " + tal(v) + " = "
              + vtext(v) + ".")
        ledtrad = ("Insättning ger \"0/0\". Skriv om så att du får två standardgränsvärden: "
                   "dela och multiplicera med " + ax_text(a) + " och " + ax_text(b) + ".")
    kontrollera_grans(f, 0, v)
    stegs = [
        steg("Ledtråd", ledtrad),
        steg("Skriv om", skriv_om + "."),
        steg("Gränsvärdet", gv),
        svar_steg(v),
    ]
    fel = [(S(1), "Kontrollera att samma uttryck i x står på båda ställena. Det blir en "
                  "faktor framför standardgränsvärdet."),
           (Rational(b, a), "Faktorn är vänd: kontrollera vilken faktor du förlänger med.")]
    return uppgift("Standardgränsvärde", 2, visning,
                   "Beräkna " + lim_text(0) + " " + ascii_ + ".",
                   [falt_grans("svar", "Gränsvärdet", v, fel)], stegs)


def mall_ensidig(rng):
    """Nivå 2: ensidiga gränsvärden vid en nollställe till nämnaren (9.18)."""
    a = rng.randint(-4, 4)
    p = R.slumpa_nollskilt(rng, -3, 3)
    q = rng.randint(-6, 6)
    N = p * x + q
    Na = N.subs(x, a)
    if Na == 0:
        raise KontrollFel("täljaren får inte vara 0 i x = a")
    kvadrat = rng.random() < 0.3
    D = (x - a) ** 2 if kvadrat else x - a
    f = N / D
    tecken = 1 if Na > 0 else -1
    hoger = oo if tecken > 0 else -oo
    vanster = hoger if kvadrat else -hoger
    tva = hoger if kvadrat else SAKNAS
    kontrollera_grans(f, a, hoger, "+")
    kontrollera_grans(f, a, vanster, "-")
    dt = R.par(x - a) + ("²" if kvadrat else "")
    nt = poly(N)
    stegs = [
        steg("Ledtråd", "Undersök täljarens värde och nämnarens tecken när x ligger nära "
             + tal(a) + ", till höger respektive till vänster."),
        steg("Från höger", "x → " + punkt_text(a, "+") + ": täljaren går mot " + tal(Na)
             + " och nämnaren mot 0⁺. Formellt \"" + tal(Na) + "/0⁺\" = " + vtext(hoger) + "."),
        steg("Från vänster", "x → " + punkt_text(a, "-") + ": täljaren går mot " + tal(Na)
             + " och nämnaren mot " + ("0⁺ (en kvadrat är aldrig negativ)" if kvadrat
                                       else "0⁻") + ". Formellt \"" + tal(Na) + "/"
             + ("0⁺" if kvadrat else "0⁻") + "\" = " + vtext(vanster) + "."),
        steg("Tvåsidigt", ("Höger- och vänstergränsvärdet är lika, så " + lim_text(a)
                           + " = " + vtext(tva) + ".") if kvadrat else
             ("Höger- och vänstergränsvärdet är olika, så gränsvärdet då x → " + tal(a)
              + " saknas.")),
    ]
    ascii_ = "(" + asc(N) + ")/(" + asc(D) + ")"
    falt = [falt_grans("hoger", "lim då x → " + punkt_text(a, "+"), hoger,
                       [(-hoger, "Fel tecken. Är nämnaren positiv eller negativ till höger om "
                                 + tal(a) + "?")]),
            falt_grans("vanster", "lim då x → " + punkt_text(a, "-"), vanster,
                       [(-vanster, "Fel tecken. Är nämnaren positiv eller negativ till "
                                   "vänster om " + tal(a) + "?")]),
            falt_grans("tva", "lim då x → " + tal(a), tva)]
    return uppgift("Ensidiga gränsvärden", 2,
                   [visa_text("f(x) ="), R.frac_del(nt, dt)],
                   "Bestäm höger- och vänstergränsvärdet samt lim_{x→" + tal(a) + "} av f(x) = "
                   + ascii_ + ".", falt, stegs,
                   instruktion="Bestäm höger- och vänstergränsvärdet och det tvåsidiga "
                               "gränsvärdet då x → " + tal(a) + ".")


# ---------------------------------------------------------------- nivå 3

TERMER = {
    "exp": (exp(x), "eˣ", "e^x", 3),
    "x3": (x ** 3, "x³", "x^3", 2),
    "x2": (x ** 2, "x²", "x^2", 2),
    "x": (x, "x", "x", 2),
    "ln": (log(x), "ln x", "ln(x)", 1),
}


def _term_text(c, namn, forst):
    c = Rational(c)
    t = TERMER[namn][1]
    k = ("" if abs(c) == 1 else tal(abs(c)))
    if forst:
        return (MINUS if c < 0 else "") + k + t
    return (" " + MINUS + " " if c < 0 else " + ") + k + t


def mall_tillvaxt(rng):
    """Nivå 3: jämför tillväxt (Sats 9.3): bryt ut den snabbast växande termen."""
    dom = rng.choice(["exp", "exp", "x3", "x2"])
    sma = [n for n in TERMER if TERMER[n][3] < TERMER[dom][3]
           or (TERMER[n][3] == 2 and TERMER[dom][3] == 2 and
               int(degree(TERMER[n][0], x)) < int(degree(TERMER[dom][0], x)))]
    if not sma:
        raise KontrollFel("inga mindre termer")
    s1, s2 = rng.choice(sma), rng.choice(sma)
    A = R.slumpa_nollskilt(rng, -3, 4)
    B = R.slumpa_nollskilt(rng, -3, 3)
    C = rng.choice([1, 2, 3, 4])
    Dk = R.slumpa_nollskilt(rng, -3, 3)
    noll = rng.random() < 0.3
    if noll:
        s0 = rng.choice(sma)
        if s0 == s1:
            raise KontrollFel("välj olika termer")
        T = A * TERMER[s1][0] + B * TERMER[s0][0]
        ttext = _term_text(A, s1, True) + _term_text(B, s0, False)
        tascii = asc(T)
        v = S(0)
    else:
        T = A * TERMER[dom][0] + B * TERMER[s1][0]
        ttext = _term_text(A, dom, True) + _term_text(B, s1, False)
        tascii = asc(T)
        v = Rational(A, C)
    N = C * TERMER[dom][0] + Dk * TERMER[s2][0]
    ntext = _term_text(C, dom, True) + _term_text(Dk, s2, False)
    nascii = asc(N)
    f = T / N
    kontrollera_grans(f, oo, v)
    dt = TERMER[dom][1]
    regel = ("exponentialfunktioner växer snabbare än potensfunktioner, som växer snabbare än "
             "logaritmfunktioner (Sats 9.3)")

    def kvot(c, n, forst):
        return (_term_text(c, n, forst).replace(TERMER[n][1], "")
                + TERMER[n][1] + "/" + dt).replace(" 1" + TERMER[n][1], " " + TERMER[n][1])

    if noll:
        bryt = ("(" + ttext + ")/(" + ntext + ") = (" + TERMER[s1][1] + "/" + dt + ") · ("
                + tal(A) + " + " + tal(B) + "·" + TERMER[s0][1] + "/" + TERMER[s1][1]
                + ")/(" + tal(C) + _term_text(Dk, s2, False) + "/" + dt + ")")
        slut = ("Alla kvoter av typen " + TERMER[s1][1] + "/" + dt + " går mot 0 eftersom "
                + regel + ". Täljarens dominerande term " + TERMER[s1][1]
                + " växer långsammare än nämnarens " + dt + ", så gränsvärdet är 0.")
        if TERMER[s0][3] > TERMER[s1][3] or (
                TERMER[s0][3] == 2 and TERMER[s1][3] == 2 and
                degree(TERMER[s0][0], x) > degree(TERMER[s1][0], x)):
            raise KontrollFel("låt täljarens första term vara den största")
    else:
        bryt = (dt + "(" + tal(A) + " + " + tal(B) + "·" + TERMER[s1][1] + "/" + dt + ") / ("
                + dt + "(" + tal(C) + " + " + tal(Dk) + "·" + TERMER[s2][1] + "/" + dt + "))")
        bryt = bryt.replace("+ " + MINUS, MINUS + " ")
        slut = ("Kvoterna " + TERMER[s1][1] + "/" + dt + " och " + TERMER[s2][1] + "/" + dt
                + " går mot 0 eftersom " + regel + ". Gränsvärdet blir " + tal(A) + "/"
                + tal(C) + " = " + vtext(v) + ".")
    stegs = [
        steg("Ledtråd", "Insättning ger \"∞/∞\". Vilken term växer snabbast? Bryt ut den "
                        "dominerande termen " + dt + " i täljare och nämnare."),
        steg("Bryt ut", bryt + "."),
        steg("Gränsvärdet", slut),
        svar_steg(v),
    ]
    return uppgift("Jämförelse av tillväxt", 3, [visa_lim(oo), R.frac_del(ttext, ntext)],
                   "Beräkna " + lim_text(oo) + " (" + tascii + ")/(" + nascii + ").",
                   [falt_grans("svar", "Gränsvärdet", v,
                               [(S(0), "Täljaren och nämnaren har samma dominerande term, "
                                       "så kvoten går inte mot 0.")] if not noll else [])],
                   stegs)


def mall_omskrivning(rng):
    """Nivå 3: trigonometriska ettan eller variabelbyte t = x − a (bokens 9.33–9.34)."""
    typ = rng.choice(["cos", "ln", "exp", "sin"])
    if typ == "cos":
        a = rng.randint(1, 4)
        bb = rng.choice([1, 1, 2, 3])
        f = (1 - cos(a * x)) / (bb * x ** 2)
        v = Rational(a * a, 2 * bb)
        at = ax_text(a)
        atp = at if a == 1 else "(" + at + ")"
        bt = (str(bb) if bb > 1 else "") + "x²"
        visning = [visa_lim(0), R.frac_del("1 " + MINUS + " cos " + at, bt)]
        ascii_ = "(1 - cos(" + at + "))/(" + (str(bb) if bb > 1 else "") + "x^2)"
        a_ = 0
        stegs = [
            steg("Ledtråd", "Insättning ger \"0/0\". Förläng med konjugatuttrycket 1 + cos "
                 + at + " och använd trigonometriska ettan."),
            steg("Förläng", "(1 " + MINUS + " cos " + at + ")/(" + bt + ") = (1 " + MINUS + " cos²"
                 + at + ")/(" + bt + "(1 + cos " + at + ")) = sin²" + at + "/(" + bt
                 + "(1 + cos " + at + "))."),
            steg("Skriv om", "= " + (tal(Rational(a * a, bb)) + " · " if a * a != bb else "")
                 + "(sin " + at + "/" + atp + ")² · 1/(1 + cos " + at + ")."),
            steg("Gränsvärdet", ("Då x → 0 går " + at + " → 0, så " if a != 1 else "Då x → 0 går ")
                 + "sin " + at + "/" + atp
                 + " → 1 (standardgränsvärde), och cos " + at + " → 1. Gränsvärdet blir "
                 + (tal(Rational(a * a, bb)) + " · " if a * a != bb else "") + "1² · 1/2 = "
                 + vtext(v) + "."),
        ]
    elif typ == "ln":
        c = rng.choice([1, 2, 3, 4, 5, 6, -2, -3, -4, -5])
        D = expand((x - 1) * (x + c))
        f = log(x) / D
        v = Rational(1, 1 + c)
        visning = [visa_lim(1), R.frac_del("ln x", poly(D))]
        ascii_ = "ln(x)/(" + asc(D) + ")"
        a_ = 1
        stegs = [
            steg("Ledtråd", "Insättning ger \"0/0\". Gör variabelbytet t = x " + MINUS
                 + " 1, så att gränsvärdet gäller då t → 0, där standardgränsvärdena gäller."),
            steg("Faktorisera", (lambda kk: kk[0] + " = " + kk[1].split(" = ", 1)[1])(
                R.kvadratkomplettera(int(D.coeff(x, 1)), int(D.coeff(x, 0)))[0]) + "."),
            steg("Variabelbyte", "Med t = x " + MINUS + " 1, dvs. x = 1 + t, och t → 0 då x → 1: "
                 "ln x/((x " + MINUS + " 1)" + R.par(x + c) + ") = ln(1 + t)/(t" + R.par(x + 1 + c)
                 .replace("x", "t") + ") = ln(1 + t)/t · 1/" + R.par(x + 1 + c).replace("x", "t")
                 + "."),
            steg("Gränsvärdet", "Standardgränsvärdet ln(1 + t)/t → 1 då t → 0 ger 1 · "
                 + kvot_text(1, 1 + c) + " = " + vtext(v) + "."),
        ]
    else:
        a = rng.randint(1, 4)
        bb = rng.randint(1, 4)
        D = expand((x - a) * (x + bb))
        if typ == "exp":
            f = (exp(x - a) - 1) / D
            ft, ftt, std = "e^(x " + MINUS + " " + str(a) + ") " + MINUS + " 1", \
                "eᵗ " + MINUS + " 1", "(eᵗ − 1)/t → 1"
            ascii_ = "(e^(x-" + str(a) + ")-1)/(" + asc(D) + ")"
        else:
            f = sin(x - a) / D
            ft, ftt, std = "sin(x " + MINUS + " " + str(a) + ")", "sin t", "sin t/t → 1"
            ascii_ = "sin(x-" + str(a) + ")/(" + asc(D) + ")"
        v = Rational(1, a + bb)
        visning = [visa_lim(a), R.frac_del(ft, poly(D))]
        if bb == a:
            fakt = poly(D) + " = (x " + MINUS + " " + str(a) + ")(x + " + str(a) + ") (konjugatregeln)"
        else:
            kk, _, _ = R.kvadratkomplettera(int(D.coeff(x, 1)), int(D.coeff(x, 0)))
            fakt = kk[0] + " = " + kk[1].split(" = ", 1)[1]
        a_ = a
        stegs = [
            steg("Ledtråd", "Insättning ger \"0/0\". Gör variabelbytet t = x " + MINUS + " "
                 + str(a) + ", så att gränsvärdet gäller då t → 0."),
            steg("Faktorisera", fakt + "."),
            steg("Variabelbyte", "Med t = x " + MINUS + " " + str(a) + ", dvs. x = t + "
                 + str(a) + ", och t → 0: uttrycket blir (" + ftt + ")/(t(t + " + str(a + bb)
                 + ")) = (" + ftt + ")/t · 1/(t + " + str(a + bb) + ")."),
            steg("Gränsvärdet", "Standardgränsvärdet " + std + " då t → 0 ger 1 · 1/"
                 + str(a + bb) + " = " + vtext(v) + "."),
        ]
    kontrollera_grans(f, a_, v)
    stegs.append(svar_steg(v))
    return uppgift("Omskrivning och variabelbyte", 3, visning,
                   "Beräkna " + lim_text(a_) + " " + ascii_ + ".",
                   [falt_grans("svar", "Gränsvärdet", v,
                               [(S(0), "Insättning ger \"0/0\", inte 0. Skriv om först.")])],
                   stegs)


def mall_potens(rng):
    """Nivå 3: variabel i både bas och exponent: (9.21) och omskrivningen (9.26)."""
    typ = rng.choice(["e_oo", "e_oo", "e_0", "x1x"])
    if typ == "e_oo":
        a = rng.choice([1, 2, 3, 4, -1, -2, -3])
        b = rng.choice([1, 2, 3, 4])
        f = (1 + Rational(a) / x) ** (b * x)
        v = exp(a * b)
        bas = "(1 + " + str(a) + "/x)" if a > 0 else "(1 " + MINUS + " " + str(-a) + "/x)"
        expo = ax_text(b)
        visning = [visa_lim(oo), K8.visa_pot(bas, expo)]
        ascii_ = ("(1 + " + str(a) if a > 0 else "(1 - " + str(-a)) + "/x)^(" + ax_text(b) + ")"
        a_ = oo
        tt = {1: "t = x", -1: "t = " + MINUS + "x"}.get(a, "t = " + ("" if a > 0 else MINUS)
                                                         + "x/" + str(abs(a)))
        ab = vtext(a * b)
        abp = ab if a * b > 0 else "(" + ab + ")"
        stegs = [
            steg("Ledtråd", "Typen \"1^∞\" är farlig: alla x måste gå mot ∞ samtidigt. "
                            "Skriv om så att standardgränsvärdet (1 + 1/t)ᵗ → e syns."),
            steg("Variabelbyte", "Sätt " + tt + ". Då är " + vtext(a) + "/x = 1/t och "
                 + ax_text(b) + " = " + ax_text(a * b, "t") + ", och t → " + ("∞" if a > 0 else
                                                                    MINUS + "∞")
                 + " då x → ∞."),
            steg("Skriv om", bas + "^(" + expo + ") = (1 + 1/t)^(" + ax_text(a * b, "t")
                 + ") = ((1 + 1/t)ᵗ)^" + abp + "."),
            steg("Gränsvärdet", "Eftersom (1 + 1/t)ᵗ → e då t → ±∞ blir gränsvärdet "
                 + vtext(v) + "."),
        ]
    elif typ == "e_0":
        a = rng.choice([1, 2, 3, 4, 5])
        b = rng.choice([1, 2, 3, 4])
        if a == b:
            raise KontrollFel("välj olika")
        f = (1 + a * x) ** (1 / (b * x))
        v = exp(Rational(a, b))
        bas = "(1 + " + ax_text(a) + ")"
        visning = [visa_lim(0), K8.visa_pot(bas, "1/(" + ax_text(b) + ")")]
        ascii_ = "(1 + " + str(a) + "x)^(1/(" + str(b) + "x))"
        a_ = 0
        stegs = [
            steg("Ledtråd", "Typen \"1^∞\" är farlig. Skriv om med f(x)^g(x) = e^(g(x) ln f(x))."),
            steg("Skriv om", bas + "^(1/(" + ax_text(b) + ")) = e^(ln(1 + " + ax_text(a)
                 + ")/(" + ax_text(b) + "))."),
            steg("Exponenten", "ln(1 + " + ax_text(a) + ")/(" + ax_text(b) + ") = " + tal(
                Rational(a, b)) + " · ln(1 + " + ax_text(a) + ")/(" + ax_text(a) + ") → "
                 + tal(Rational(a, b)) + " · 1 då x → 0 (standardgränsvärdet ln(1 + t)/t → 1)."),
            steg("Gränsvärdet", "Exponentialfunktionen är kontinuerlig, så gränsvärdet blir "
                 + vtext(v) + "."),
        ]
    else:
        c = rng.choice([1, 2, 3])
        f = x ** (Rational(c) / x)
        v = S(1)
        visning = [visa_lim(oo), K8.visa_pot("x", (str(c) if c > 1 else "1") + "/x")]
        ascii_ = "x^(" + str(c) + "/x)"
        a_ = oo
        stegs = [
            steg("Ledtråd", "Typen \"∞⁰\" är farlig. Skriv om med f(x)^g(x) = e^(g(x) ln f(x))."),
            steg("Skriv om", "x^(" + str(c) + "/x) = e^(" + str(c) + " ln x/x)."),
            steg("Exponenten", str(c) + " · ln x/x → " + str(c) + " · 0 = 0 då x → ∞, eftersom "
                 "logaritmfunktioner växer långsammare än potensfunktioner."),
            steg("Gränsvärdet", "Gränsvärdet blir e⁰ = 1."),
        ]
    kontrollera_grans(f, a_, v)
    stegs.append(svar_steg(v))
    return uppgift("Variabel i bas och exponent", 3, visning,
                   "Beräkna " + lim_text(a_) + " " + ascii_ + ".",
                   [falt_grans("svar", "Gränsvärdet", v,
                               [(S(1), "\"1^∞\" är en farlig typ: det går inte att låta "
                                       "basen gå mot 1 först. Skriv om.")])], stegs)


# ---------------------------------------------------------------- register

MALLAR = {
    "insattning": mall_insattning,
    "faktor": mall_faktor,
    "rat_oo": mall_rat_oo,
    "konjugat": mall_konjugat,
    "standard": mall_standard,
    "ensidig": mall_ensidig,
    "tillvaxt": mall_tillvaxt,
    "omskrivning": mall_omskrivning,
    "potens": mall_potens,
}

NIVAER = {
    1: ["insattning", "faktor", "rat_oo"],
    2: ["konjugat", "standard", "ensidig"],
    3: ["tillvaxt", "omskrivning", "potens"],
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

SAKNAS_ORD = re.compile(r"^(saknas|finns inte|existerar inte|existerar ej|finns ej|ej|nej|"
                        r"inget|odefinierat?|dne)\.?$")


def tolka_grans(text):
    t = text.strip().lower()
    t = re.sub(r"^.*=", "", t).strip()
    if SAKNAS_ORD.match(t):
        return SAKNAS
    t = (t.replace("∞", "oo").replace("infinity", "oo").replace("oändligheten", "oo")
         .replace("oändligt", "oo").replace("inf", "oo").replace("+oo", "oo"))
    t = t.replace(MINUS, "-")
    return K8.tolka(t)


def ratta_grans(kf, text):
    if R.UNGEFAR in text:
        return {"status": "tolkningsfel", "meddelande": "Svaret ska vara exakt, utan ≈."}
    try:
        elev = tolka_grans(text)
        if elev != SAKNAS and elev.free_symbols:
            raise ValueError
    except Exception:
        return {"status": "tolkningsfel",
                "meddelande": "Jag kunde inte läsa svaret. Skriv t.ex. 3/2, ln(3)/2, e^6, "
                              "oo (för ∞), -oo eller saknas."}
    facit = SAKNAS if kf["varde"] == SAKNAS else sympify(kf["varde"])
    if facit == SAKNAS:
        if elev == SAKNAS:
            return {"status": "ratt", "meddelande": "Rätt!"}
        return {"status": "fel",
                "meddelande": "Inte rätt. Jämför höger- och vänstergränsvärdet. Är de lika?"}
    if elev == SAKNAS:
        return {"status": "fel",
                "meddelande": "Gränsvärdet finns här (" + ("ett oegentligt gränsvärde räknas "
                              "också" if facit in (oo, -oo) else "det är ett tal")
                              + "). Försök igen."}
    if facit in (oo, -oo):
        if elev == facit:
            return {"status": "ratt", "meddelande": "Rätt!"}
        if elev == -facit:
            return {"status": "fel", "meddelande": "Nästan: fel tecken. Kontrollera tecknet "
                                                    "på täljare och nämnare."}
        return {"status": "fel", "meddelande": "Inte rätt. Uttrycket växer obegränsat. "
                                               "Öppna nästa steg om du vill ha hjälp."}
    if elev in (oo, -oo):
        return {"status": "fel",
                "meddelande": "Inte rätt: gränsvärdet är ändligt. Öppna nästa steg om du "
                              "vill ha hjälp."}
    if K8._lika(elev, facit):
        if R.DECIMAL.search(text) and not (facit.is_Rational and facit.is_integer):
            return {"status": "ej_forenklat",
                    "meddelande": "Rätt värde, men skriv det exakt (bråk, ln, e, π) i stället "
                                  "för som decimaltal."}
        return {"status": "ratt", "meddelande": "Rätt!"}
    for u, medd in kf.get("fel", []):
        u = sympify(u)
        if u not in (oo, -oo) and K8._lika(elev, u):
            return {"status": "fel", "meddelande": medd}
    return {"status": "fel",
            "meddelande": "Inte rätt. Öppna nästa steg om du vill ha hjälp."
                          + (R.EXAKT_TIPS if R.DECIMAL.search(text) else "")}


def ratta_val(kf, text):
    if text == kf["ratt"]:
        return {"status": "ratt", "meddelande": "Rätt!"}
    return {"status": "fel", "meddelande": kf.get("medd", "Inte rätt.")}


RATTARE = {"grans": ratta_grans, "val": ratta_val}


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
