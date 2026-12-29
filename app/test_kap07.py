"""Automatiskt test av mallarna för kapitel 7 (Funktionsbegreppet).

Genererar N uppgifter per mall och kontrollerar, oberoende av generatorns egna
kontroller, det studenten SER:
  1. Funktionen läses ut ur uppgiftstexten och facit räknas om med SymPy på ett annat
     sätt än mallen gör: definitionsmängd med continuous_domain, värdemängd med
     function_range, sammansättning genom insättning, jämn/udda genom f(−x).
  2. Svaret som visas i lösningsstegen godkänns av rättningen (även mängden skriven
     som villkor, t.ex. "x ≥ 3 och x ≠ 5").
  3. Rättningen underkänner fel svar.
  4. Inga decimaltal och inget ≈ i uppgift, steg eller facit.

Kör:  python3 test_kap07.py [antal per mall, standard 500]
"""

import json
import re
import sys

from sympy import FiniteSet, Interval, S, Symbol, simplify, sympify
from sympy.calculus.util import continuous_domain, function_range

import kap07 as K
from kap07 import x

R_ = S.Reals


def funktion_ur_text(u):
    """Läs ut f(x) och eventuell definitionsmängd ur uppgiftstexten."""
    t = u["uppgift_text"]
    m = re.match(r"f\(x\) = (.*?)\. (Bestäm|Är)", t)
    del_ = m.group(1)
    if ", " in del_:
        uttr, d = del_.rsplit(", ", 1)
        D = K.tolka_mangd(d.replace("x ∈ ℝ", "R"))
    else:
        uttr, D = del_, None
    return K.tolka_uttryck(uttr), D


def svar_rad(u):
    return u["steg"][-1]["text"]


def ratt(u, svar):
    return K.ratta(u, svar)


def kontroll(namn, u):
    fel = []
    allt = json.dumps(u, ensure_ascii=False)
    if re.search(r"\d\.\d", allt.replace("...", "")) or "≈" in allt:
        fel.append("decimaltal eller ≈ i uppgiften")
    sv = svar_rad(u)

    if namn.startswith("df_"):
        f, _ = funktion_ur_text(u)
        D = continuous_domain(f, x, R_)
        facit = sympify(u["facit"]["df"]["mangd"])
        if D != facit:
            fel.append("D_f: continuous_domain ger " + str(D) + ", mallen " + str(facit))
        visad = re.search(r"D_f = (.*?)(, dvs\. (.*))?\.$", sv)
        for text in filter(None, [visad.group(1), visad.group(3)]):
            r = ratt(u, {"df": text})["df"]
            if r["status"] != "ratt":
                fel.append("visat svar underkänt: " + text + " -> " + r["meddelande"])
        # Fel svar: ℝ när D_f är mindre, och en utesluten punkt när D_f = ℝ.
        if facit != R_:
            if ratt(u, {"df": "R"})["df"]["status"] == "ratt":
                fel.append("ℝ godkänt fast D_f ≠ ℝ")
        else:
            if ratt(u, {"df": "x != 0"})["df"]["status"] == "ratt":
                fel.append("x != 0 godkänt fast D_f = ℝ")

    elif namn == "delregler":
        rader = u["visning"][0]["rader"]
        delar = []
        for uttr, villk in rader:
            delar.append((K.tolka_uttryck(uttr), K.tolka_mangd(villk)))
        for fid in ("v1", "v2"):
            etikett = next(f["etikett"] for f in u["falt"] if f["id"] == fid)
            v = K.tolka_uttryck(etikett[2:-1])
            traff = [e for e, M in delar if M.contains(v) == True]   # noqa: E712
            if len(traff) != 1:
                fel.append("x = " + str(v) + " ligger i " + str(len(traff)) + " delregler")
                continue
            varde = traff[0].subs(x, v)
            m = re.search(re.escape(etikett) + r" = ([^ .]+(?:/\d+)?)", sv)
            if K.tolka_uttryck(m.group(1)) != varde:
                fel.append("fel funktionsvärde i svaret för " + etikett)
            if ratt(u, {fid: m.group(1)})[fid]["status"] != "ratt":
                fel.append("visat svar underkänt för " + etikett)
            if ratt(u, {fid: str(varde + 1)})[fid]["status"] == "ratt":
                fel.append("fel värde godkänt för " + etikett)

    elif namn == "jamn_udda":
        f, _ = funktion_ur_text(u)
        if simplify(f.subs(x, -x) - f) == 0:
            typ = "jämn"
        elif simplify(f.subs(x, -x) + f) == 0:
            typ = "udda"
        else:
            typ = "varken jämn eller udda"
        if u["facit"]["typ"]["ratt"] != typ:
            fel.append("jämn/udda: borde vara " + typ)
        if ratt(u, {"typ": typ})["typ"]["status"] != "ratt":
            fel.append("rätt val underkänt")
        for annat in {"jämn", "udda", "varken jämn eller udda"} - {typ}:
            if ratt(u, {"typ": annat})["typ"]["status"] == "ratt":
                fel.append("fel val godkänt: " + annat)
        if "(−x)" not in u["steg"][1]["text"]:
            fel.append("f(−x) är inte insatt i steget")

    elif namn == "sammansattning":
        m = re.match(r"f\(x\) = (.*?) och g\(x\) = (.*?)\. Bestäm", u["uppgift_text"])
        f = K.tolka_uttryck(m.group(1).split(", ")[0])
        g = K.tolka_uttryck(m.group(2).split(", ")[0])
        visat = re.match(r"\(f∘g\)\(x\) = (.*) och \(g∘f\)\(x\) = (.*)\. Ordningen", sv)
        for fid, oberoende, text in (("fg", f.subs(x, g), visat.group(1)),
                                     ("gf", g.subs(x, f), visat.group(2))):
            k = u["facit"][fid]
            if simplify(sympify(k["uttryck"]) - oberoende) != 0:
                fel.append(fid + ": facit stämmer inte med insättning")
            if ratt(u, {fid: text})[fid]["status"] != "ratt":
                fel.append(fid + ": visat svar underkänt: " + text)
            if ratt(u, {fid: str(oberoende + 1)})[fid]["status"] == "ratt":
                fel.append(fid + ": fel svar godkänt")
        # Omvänd ordning ska ge det riktade felmeddelandet.
        r = ratt(u, {"fg": str(g.subs(x, f))})["fg"]
        if "g∘f" not in r["meddelande"]:
            fel.append("omvänd ordning känns inte igen")

    elif namn.startswith("invers_"):
        f, Df = funktion_ur_text(u)
        V = function_range(f, x, Df)
        facit_D = sympify(u["facit"]["dinv"]["mangd"])
        if V != facit_D:
            fel.append("V_f: function_range ger " + str(V) + ", mallen " + str(facit_D))
        finv = sympify(u["facit"]["finv"]["uttryck"])
        for p in K.inre_punkter(facit_D):
            if simplify(f.subs(x, finv.subs(x, p)) - p) != 0:
                fel.append("f(f⁻¹(" + str(p) + ")) ≠ " + str(p))
                break
        visat = re.match(r"f⁻¹\(x\) = (.*), D_f⁻¹ = (.*)\.$", sv)
        if ratt(u, {"finv": visat.group(1)})["finv"]["status"] != "ratt":
            fel.append("visad invers underkänd: " + visat.group(1))
        if ratt(u, {"finv": visat.group(1).replace("x", "y")})["finv"]["status"] != "ratt":
            fel.append("invers skriven med y underkänd")
        if ratt(u, {"dinv": visat.group(2)})["dinv"]["status"] != "ratt":
            fel.append("visad D_f⁻¹ underkänd: " + visat.group(2))
        if ratt(u, {"finv": "1/(" + str(f) + ")"})["finv"]["status"] == "ratt":
            fel.append("1/f godkänt som invers")
        if ratt(u, {"finv": str(finv + 1)})["finv"]["status"] == "ratt":
            fel.append("fel invers godkänd")
    return fel


def testa_mangdtolkning():
    """Bokens notation och villkor läses som samma mängd."""
    fall = [
        ("[1,oo[", Interval(1, S.Infinity)),
        ("[1,∞[", Interval(1, S.Infinity)),
        ("]-oo,2[ U ]2,oo[", R_ - FiniteSet(2)),
        ("x >= 1, x != 2", Interval(1, S.Infinity) - FiniteSet(2)),
        ("x ≥ 1 och x ≠ 2", Interval(1, S.Infinity) - FiniteSet(2)),
        ("D_f = [-3,5]", Interval(-3, 5)),
        ("-3 <= x < 5", Interval.Ropen(-3, 5)),
        ("x != +-3", R_ - FiniteSet(-3, 3)),
        ("R", R_),
        ("ℝ", R_),
        ("(2, oo)", Interval.open(2, S.Infinity)),
        ("x > 1/2", Interval.open(S(1) / 2, S.Infinity)),
        ("x > 0,5", Interval.open(S(1) / 2, S.Infinity)),
        ("3 > x", Interval.open(-S.Infinity, 3)),
    ]
    fel = []
    for text, M in fall:
        try:
            if K.tolka_mangd(text) != M:
                fel.append(text + " -> " + str(K.tolka_mangd(text)))
        except Exception as e:
            fel.append(text + " -> " + repr(e))
    return fel


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    totalt = 0
    fel_mangd = testa_mangdtolkning()
    print("Mängdtolkning:", "ok" if not fel_mangd else fel_mangd)
    totalt += len(fel_mangd)
    for namn in K.MALLAR:
        fel = []
        unika = set()
        for seed in range(n):
            try:
                u = K.generera(mall=namn, seed=seed)
            except Exception as e:
                fel.append((seed, "genereringsfel: " + repr(e)))
                continue
            unika.add(u["uppgift_text"])
            try:
                for f in kontroll(namn, u):
                    fel.append((seed, f))
            except Exception as e:
                fel.append((seed, "testfel: " + repr(e) + " i " + u["uppgift_text"]))
        totalt += len(fel)
        print(f"{namn:16s} {n} uppgifter, {len(unika)} olika, {len(fel)} fel")
        for seed, f in fel[:5]:
            print("   seed", seed, ":", f)
    print("TOTALT", totalt, "fel")
    sys.exit(1 if totalt else 0)


if __name__ == "__main__":
    main()
