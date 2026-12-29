"""Automatiskt test av mallarna för kapitel 8 (Elementära funktioner).

Genererar N uppgifter per mall och kontrollerar, oberoende av mallarnas egna
kontroller, det studenten SER:
  1. Uppgiften läses ut ur texten och facit räknas om med SymPy på ett annat sätt:
     logaritmer och trigvärden direkt, ekvationer med solveset, hjälpvinkeln med
     expand_trig.
  2. Svaret som visas i sista lösningssteget godkänns av rättningen.
  3. Rättningen underkänner fel svar (och känner igen falska rötter).
  4. Inga decimaltal och inget ≈ i uppgift, steg eller facit.

Kör:  python3 test_kap08.py [antal per mall, standard 300]
"""

import json
import re
import sys

from sympy import (E, Eq, Interval, S, acos, asin, atan, cos, expand_trig, log, pi,
                   simplify, sin, solveset, sympify, tan)

import kap08 as K
from kap08 import x

FUNK = {"sin": sin, "cos": cos, "tan": tan, "arcsin": asin, "arccos": acos, "arctan": atan}


def text_till_sympy(t):
    """Bokens skrivsätt i en uppgift till något tolka() förstår."""
    t = t.replace("ˣ", "^x").replace("ln e", "ln(e)^").replace("lg ", "lg ")
    t = re.sub(r"e\^\(", "e^(", t)
    return t


def las_ekvation(text):
    """'e^(2x + 4) + 3 = 6' -> vänsterled − högerled."""
    vl, hl = text.split(" = ")
    return K.tolka(text_till_sympy(vl)) - K.tolka(text_till_sympy(hl))


def trig_uttryck(t):
    """'sin 5π/6', 'cos(−π/3)', 'arcsin(sin 7π/3)', 'arccos(−1/√2)' -> SymPy-värde."""
    t = t.strip()
    m = re.fullmatch(r"(arcsin|arccos|arctan|sin|cos|tan)\s*\((.*)\)", t) or \
        re.fullmatch(r"(arcsin|arccos|arctan|sin|cos|tan)\s+(.*)", t)
    return FUNK[m.group(1)](trig_uttryck(m.group(2)) if re.match(r"[a-z]", m.group(2))
                            else K.tolka(m.group(2)))


def kontroll(namn, u):
    fel = []
    allt = json.dumps(u, ensure_ascii=False)
    if re.search(r"\d\.\d", re.sub(r"\(8\.\d+\)", "", allt)) or "≈" in allt:
        fel.append("decimaltal eller ≈ i uppgiften")
    sv = u["steg"][-1]["text"]
    fid = u["falt"][0]["id"]
    kf = u["facit"][fid]
    ut = u["uppgift_text"]

    def ratt(text):
        return K.ratta(u, {fid: text})[fid]

    if namn in ("logvarde", "loglagar"):
        m = re.match(r"(Beräkna|Förenkla) (.*?)( exakt)?\.$", ut)
        uttr = m.group(2)
        # Bokens ²log a, lg a, ln e^k -> SymPy
        t = re.sub(r"ln e([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)", lambda mm: "(" + mm.group(1).translate(
            str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")) + ")", uttr)
        t = re.sub(r"lg (\S+)", r"log_10 \1", t)
        oberoende = simplify(K.tolka(t))
        facit = sympify(kf["varde"])
        if simplify(oberoende - facit) != 0 and abs(float(oberoende - facit)) > 1e-12:
            fel.append("värdet stämmer inte: " + str(oberoende) + " mot " + str(facit))
        visat = sv.split(" = ")[-1]
        if ratt(visat)["status"] != "ratt":
            fel.append("visat svar underkänt: " + visat)
        if ratt(str(facit + 1))["status"] == "ratt":
            fel.append("fel svar godkänt")

    elif namn == "radianer":
        visat = sv.split(" = ")[-1].replace(" rad", "").replace("°", "")
        if ratt(visat)["status"] != "ratt":
            fel.append("visat svar underkänt: " + visat)
        if "grader" in ut:
            r = K.tolka(re.search(r"Skriv (.*) rad i grader", ut).group(1))
            if simplify(r * 180 / pi - sympify(kf["varde"])) != 0:
                fel.append("gradtalet stämmer inte")
        else:
            g = K.tolka(re.search(r"Skriv (.*)° i radianer", ut).group(1))
            if simplify(g * pi / 180 - sympify(kf["varde"])) != 0:
                fel.append("radianerna stämmer inte")

    elif namn in ("trigvarde", "arcus", "arcus_sammansatt"):
        uttr = re.match(r"Beräkna (.*) exakt\.$", ut).group(1)
        oberoende = trig_uttryck(uttr)
        if simplify(oberoende - sympify(kf["varde"])) != 0:
            fel.append("värdet stämmer inte: " + str(oberoende))
        visat = sv.split(" = ")[-1]
        if ratt(visat)["status"] != "ratt":
            fel.append("visat svar underkänt: " + visat)
        if ratt(str(sympify(kf["varde"]) + 1))["status"] == "ratt":
            fel.append("fel svar godkänt")

    elif namn in ("expekv", "logekv", "expsubst"):
        ekv = re.match(r"Lös ekvationen (.*?)( exakt)?\.$", ut).group(1)
        f = las_ekvation(ekv)
        # solveset tar ibland med falska rötter för logaritmer; behåll bara de x där
        # ekvationen verkligen gäller (alla logaritmer reella).
        kand = solveset(f, x, S.Reals)
        losn = {r for r in kand if simplify(f.subs(x, r)) == 0}
        facit = [sympify(r) for r in kf["rotter"]]
        if len(losn) != len(facit) or not all(any(simplify(r - l) == 0 for l in losn)
                                              for r in facit):
            fel.append("solveset ger andra lösningar: " + str(losn))
        visat = sv
        if ratt(visat)["status"] != "ratt":
            fel.append("visat svar underkänt: " + visat)
        if ratt("x = " + str(facit[0] + 1))["status"] == "ratt":
            fel.append("fel svar godkänt")
        if kf.get("falska"):
            r = ratt(visat + ", x = " + str(sympify(kf["falska"][0])))
            if "falsk" not in r["meddelande"]:
                fel.append("falsk rot känns inte igen")

    elif namn in ("trigekv", "trigekv_inre"):
        ekv = re.match(r"Lös ekvationen (.*) \(alla lösningar\)\.$", ut).group(1)
        vl, hl = ekv.split(" = ")
        m = re.fullmatch(r"(sin|cos|tan)\s*(?:\((.*)\)|(.*))", vl)
        inre = K.tolka((m.group(2) or m.group(3)).replace("π", "pi"))
        f = FUNK[m.group(1)](inre) - K.tolka(hl)
        losn = solveset(f, x, Interval(-4 * pi, 4 * pi))
        oberoende = {simplify(v / pi) for v in losn}
        fam = [(S(a), S(d)) for a, d in kf["familjer"]]
        if oberoende != K.familj_varden(fam):
            fel.append("lösningarna stämmer inte med solveset")
        visat = sv.replace(", k ∈ ℤ", "")
        if ratt(visat)["status"] != "ratt":
            fel.append("visat svar underkänt: " + visat)
        if len(fam) > 1 and ratt(K.familj_text(*fam[0]))["status"] == "ratt":
            fel.append("bara en lösningsfamilj godkänd")
        if ratt("x = " + K.pi_text(fam[0][0]).replace("π", "pi"))["status"] == "ratt":
            fel.append("enstaka lösning godkänd")

    elif namn == "trig_lika":
        ekv = re.match(r"Lös ekvationen (.*) \(alla lösningar\)\.$", ut).group(1)
        sidor = []
        for led in ekv.split(" = "):
            m = re.fullmatch(r"(sin|cos)\s*(?:\((.*)\)|(.*))", led)
            sidor.append(FUNK[m.group(1)](K.tolka((m.group(2) or m.group(3)).replace("π", "pi"))))
        f = sidor[0] - sidor[1]
        fam = [(S(a), S(d)) for a, d in kf["familjer"]]
        facit = K.familj_varden(fam)
        # Oberoende: alla facitvärden uppfyller ekvationen exakt ...
        def noll(v):
            return simplify(v) == 0 or abs(v.evalf(50)) < 1e-40
        if not all(noll(f.subs(x, t * pi)) for t in facit):
            fel.append("ett facitvärde uppfyller inte ekvationen")
        # ... och inga andra nollställen finns (numerisk sökning med tät provtagning).
        import numpy as np
        from sympy import lambdify
        fn = lambdify(x, f, "numpy")
        g = lambdify(x, f.diff(x), "numpy")
        xs = np.linspace(-4 * np.pi, 4 * np.pi, 200001)
        ys = fn(xs)
        kand = list(xs[:-1][np.sign(ys[:-1]) != np.sign(ys[1:])])
        # Dubbelrötter (inget teckenbyte): lokala minima av |f| nära 0, förfinade med nsolve.
        ay = np.abs(ys)
        i = np.where((ay[1:-1] < ay[:-2]) & (ay[1:-1] <= ay[2:]) & (ay[1:-1] < 1e-2))[0] + 1
        from sympy import nsolve
        for xi in xs[i]:
            try:
                kand.append(float(nsolve(f.diff(x), x, xi)))
            except Exception:
                kand.append(float(xi))
        fv = [float(t) * np.pi for t in facit]
        for r in kand:
            if abs(float(f.subs(x, r).evalf())) > 1e-6:
                continue
            if min(abs(r - v) for v in fv) > 1e-3 and abs(r) < 4 * np.pi - 1e-3:
                fel.append("nollställe utanför facit nära x = %.4f" % r)
                break
        visat = sv.split(", k ∈ ℤ")[0]
        if ratt(visat)["status"] != "ratt":
            fel.append("visat svar underkänt: " + visat)
        if ratt(K.familj_text(*fam[0]))["status"] == "ratt":
            fel.append("bara en lösningsfamilj godkänd")

    elif namn == "hjalpvinkel":
        uttr = re.match(r"Skriv (.*) som en enda sinusfunktion\.$", ut).group(1)
        t = re.sub(r"(\d)\s+(sin|cos) x", r"\1*\2(x)", uttr)
        t = re.sub(r"(sin|cos) x", r"\1(x)", t)
        orig = K.tolka(t)
        facit = sympify(kf["uttryck"])
        if simplify(expand_trig(facit) - orig) != 0:
            fel.append("facit stämmer inte med uppgiften")
        visat = sv.split(" = ")[-1].replace("π", "pi").replace("√2", "sqrt(2)")
        if ratt(visat)["status"] != "ratt":
            fel.append("visat svar underkänt: " + visat)
        if ratt(str(orig))["status"] != "ej_forenklat":
            fel.append("uppgiften själv godkänd som svar")
    return fel


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    totalt = 0
    for namn in K.MALLAR:
        fel, unika = [], set()
        for seed in range(n):
            try:
                u = K.generera(mall=namn, seed=seed)
            except Exception as e:
                fel.append((seed, "genereringsfel: " + repr(e)))
                continue
            unika.add(u["uppgift_text"])
            try:
                fel += [(seed, f) for f in kontroll(namn, u)]
            except Exception as e:
                fel.append((seed, "testfel: " + repr(e) + " i " + u["uppgift_text"]))
        totalt += len(fel)
        print(f"{namn:18s} {n} uppgifter, {len(unika)} olika, {len(fel)} fel")
        for seed, f in fel[:5]:
            print("   seed", seed, ":", f)
    print("TOTALT", totalt, "fel")
    sys.exit(1 if totalt else 0)


if __name__ == "__main__":
    main()
