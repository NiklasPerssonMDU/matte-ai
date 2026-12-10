"""Automatiskt test av mallarna för rationella uttryck.

Genererar N uppgifter per mall och kontrollerar, oberoende av generatorns egna
kontroller, att det studenten SER stämmer:
  1. Uppgiftstexten, tolkad på nytt, är lika med svarstexten.
  2. Förutsättningarna = nämnarnas nollställen i uppgiftstexten.
  3. Rättningen godkänner facit, underkänner fel svar och säger "går att förkorta"
     om studenten skriver av uppgiften utan att förenkla.
  4. Kvadratkompletteringsuppgifter går inte att lösa med enbart konjugat-
     eller kvadreringsregeln (då vore mallen fel nivå).

Kör:  python3 test_rationella.py [antal per mall, standard 2000]
"""

import json
import re
import sys
from collections import Counter

from sympy import Poly, cancel, denom, expand, solve, sqrt

import rationella as R


def text_till_uttryck(visning):
    delar = []
    for d in visning:
        if d["typ"] == "brak":
            delar.append("(" + d["taljare"] + ")/(" + d["namnare"] + ")")
        else:
            delar.append("-" if d["op"] == R.MINUS else "+")
    return R.tolka(" ".join(delar).replace(R.MINUS, "-"))


def namnare_rotter(visning):
    rotter = set()
    for d in visning:
        if d["typ"] == "brak":
            rotter |= set(solve(R.tolka(d["namnare"]), R.x))
    return rotter


def ar_regel(taljare):
    """Sant om x² + bx + c är en kvadrerings- eller konjugatregel."""
    _, b, c = Poly(taljare, R.x).all_coeffs()
    return b == 0 and c < 0 and sqrt(-c).is_integer or (b ** 2 == 4 * c)


def testa_mall(namn, n):
    fel = []
    for seed in range(n):
        try:
            u = R.generera(mall=namn, seed=seed)
        except Exception as e:
            fel.append((seed, "genereringsfel: " + repr(e)))
            continue
        uppg = text_till_uttryck(u["visning"])
        svar_text = u["svar_text"]
        svar = R.tolka(svar_text)
        if cancel(uppg - svar) != 0:
            fel.append((seed, "svarstexten stämmer inte med uppgiftstexten"))
        rotter = namnare_rotter(u["visning"])
        if sorted(str(r) for r in rotter) != sorted(u["villkor_lista"]):
            fel.append((seed, "förutsättningarna stämmer inte"))
        if R.kontrollera_svar(u["svar"], svar_text)["status"] != "ratt":
            fel.append((seed, "rättningen godkänner inte facit"))
        if R.kontrollera_svar(u["svar"], svar_text + " + 1")["status"] != "fel":
            fel.append((seed, "rättningen godkänner ett fel svar"))
        # Förutsättningar: facits egen text godkänns, tom ruta ger påminnelse,
        # och bara det förkortade svarets nämnare ger tipset om ursprungsuppgiften.
        lista = u["villkor_lista"]
        if R.kontrollera_villkor(u["svar"], lista, u["villkor"])["status"] != "ratt":
            fel.append((seed, "förutsättningstexten godkänns inte: " + u["villkor"]))
        skrivet = u["villkor"].replace("≠", "!=").replace("±", "+-").replace(R.MINUS, "-")
        if R.kontrollera_villkor(u["svar"], lista, skrivet)["status"] != "ratt":
            fel.append((seed, "förutsättningar skrivna med != godkänns inte: " + skrivet))
        if R.kontrollera_villkor(u["svar"], lista, "")["status"] != "tom":
            fel.append((seed, "tom förutsättningsruta ger ingen påminnelse"))
        nsv = denom(cancel(svar))
        efter = sorted(solve(nsv, R.x)) if nsv.free_symbols else []
        if efter and len(efter) < len(lista):
            txt = ", ".join("x ≠ " + R.tal(v) for v in efter)
            r = R.kontrollera_villkor(u["svar"], lista, txt)
            if r["status"] != "fel" or "ursprungliga" not in r["meddelande"]:
                fel.append((seed, "fel förutsättning (bara svarets nämnare) upptäcks inte"))
        if len(u["visning"]) == 1:
            d = u["visning"][0]
            oforenklat = "(" + d["taljare"] + ")/(" + d["namnare"] + ")"
            if R.kontrollera_svar(u["svar"], oforenklat)["status"] != "ej_forenklat":
                fel.append((seed, "oförenklat svar godkänns"))
        if namn == "kvadratkomplettering":
            t = R.tolka(u["visning"][0]["taljare"])
            if ar_regel(t):
                fel.append((seed, "täljaren kräver inte kvadratkomplettering"))
        # Mallarna räknar exakt: inga decimaltal och inga ≈ i det studenten ser.
        allt = json.dumps(u, ensure_ascii=False)
        if re.search(r"\d\.\d", allt) or "≈" in allt:
            fel.append((seed, "decimaltal eller ≈ i uppgift eller lösning"))
        if not u["steg"] or u["steg"][-1]["rubrik"] != "Svar":
            fel.append((seed, "lösningen slutar inte med ett svar"))
    return fel


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    totalt = 0
    for namn in R.MALLAR:
        fel = testa_mall(namn, n)
        totalt += len(fel)
        unika = len({R.generera(mall=namn, seed=s)["visning"][0]["taljare"]
                     + R.generera(mall=namn, seed=s)["visning"][-1]["namnare"]
                     for s in range(min(n, 300))})
        status = "OK " if not fel else "FEL"
        print(f"{status} {namn:22s} {n} uppgifter, {len(fel)} fel, "
              f"{unika} olika uppgifter bland de första {min(n, 300)}")
        for seed, msg in fel[:5]:
            print("     seed", seed, msg)
        if fel:
            print("    ", Counter(m for _, m in fel).most_common(3))
    sys.exit(1 if totalt else 0)


if __name__ == "__main__":
    main()
