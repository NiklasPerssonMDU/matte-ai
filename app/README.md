# Övningsverktyg – prototyp

Statisk webbsida utan server. Uppgifterna skapas av mallar i Python och kontrolleras
med SymPy, som körs i studentens webbläsare via Pyodide. Inget sparas och inget skickas
någonstans.

## Filer

Varje kapitel i kursboken (*Endimensionell analys*) har en egen Python-modul med mallar.
Webbsidan har en kapitelväljare. Kapitel som saknar modul visas som "kommer snart".

- `kap07.py` – kapitel 7, Funktionsbegreppet (se tabellen nedan).
- `kap08.py` – kapitel 8, Elementära funktioner (se tabellen nedan).
- `rationella.py` – repetition: förenkling av rationella uttryck.
- `test_kap07.py`, `test_kap08.py`, `test_rationella.py` – automatiska tester. De genererar många
  uppgifter per mall och kontrollerar det studenten ser, oberoende av mallens egna
  kontroller.
- `index.html` – webbsidan: välj kapitel och nivå, kontrollera svar, steg för steg,
  kopiera en metodlåst prompt till egen AI (läses från `../prompter/`).

Varje modul har samma gränssnitt mot webbsidan: `KAPITEL` (namn, nivåer, promptfil),
`info_json()`, `generera_json(mall, niva)` och `ratta_json(uppgift, svar)`. En uppgift
beskriver själv vilka svarsfält den har (`falt`), så att sidan inte behöver ändras när ett
nytt kapitel läggs till. Lägg bara till modulen i `KAPITEL` och `MODULFILER` i
`index.html` och i `PUBLIKT` i `publicera.sh`.

## Mallar, kapitel 7

| Mall | Nivå | Exempel | Svarsfält |
| --- | --- | --- | --- |
| Definitionsmängd, rottecken | 1 | f(x) = √(2x − 6) | D_f |
| Definitionsmängd, bråk | 1 | f(x) = 3/(x² − 4) | D_f |
| Delregler | 1 | tre delregler, f(2) och f(1/2) | två tal |
| Jämn eller udda | 1 | f(x) = x³ − 4x | val |
| Definitionsmängd, två villkor | 2 | f(x) = √(x − 3) + 2/(x − 5) | D_f |
| Sammansättning | 2 | f(x) = x² + 1, g(x) = 2x − 3 | (f∘g)(x), (g∘f)(x) |
| Invers, linjär | 2 | f(x) = 3x + 9, −2 ≤ x ≤ 3 | f⁻¹(x), D_f⁻¹ |
| Invers, andragrad | 3 | f(x) = (x + 1)² + 4, x ≥ −1 | f⁻¹(x), D_f⁻¹ |
| Invers, bråk | 3 | f(x) = 2/(x − 4) − 2, x > 4 | f⁻¹(x), D_f⁻¹ |

Mängder kan skrivas med bokens intervall (`[3,oo[`, `]-oo,2[ U ]2,oo[`), som villkor
(`x >= 3, x != 5`) eller `R`. Rättningen ger riktade ledtrådar, t.ex. om studenten
förväxlar f∘g och g∘f, skriver 1/f(x) som invers eller väljer fel tecken framför roten.

Ingen mall för växande/avtagande och begränsad: de bygger på resonemang och graf. De
ingår i prompten.

## Mallar, kapitel 8

| Mall | Nivå | Exempel | Svarsfält |
| --- | --- | --- | --- |
| Logaritmvärde | 1 | ⁴log 8, ³log(1/27), ln e⁻⁴ | exakt tal |
| Radianer | 1 | 135° i radianer, 5π/6 i grader | exakt tal |
| Exakt trigonometriskt värde | 1 | sin(−7π/6), tan 2π/3 | exakt tal |
| Arcusfunktion | 1 | arccos(−1/√2) | exakt tal |
| Logaritmlagar | 2 | ²log 24 + ²log 2 − ²log 3 | heltal |
| Exponentialekvation | 2 | e^(2x − 3) = 5 | lösning |
| Trigonometrisk ekvation | 2 | cos x = −√3/2 | alla lösningar |
| Arcus av trigonometrisk funktion | 2 | arcsin(sin 2π/3) | exakt tal |
| Logaritmekvation | 3 | ln(x − 1) + ln(x + 5) = ln 55 | lösning (falsk rot) |
| Exponentialekvation, substitution | 3 | 4ˣ − 7·2ˣ − 8 = 0 | lösning |
| Trigonometrisk ekvation, inre funktion | 3 | sin 2x = 1/2, cos(x + π/3) = √3/2 | alla lösningar |
| Hjälpvinkelmetoden | 3 | √3 sin x + cos x | R·sin(x + φ) |

Trigonometriska lösningar skrivs som `x = pi/4 + k*2pi, x = -pi/4 + k*2pi`. Rättningen
jämför vilka x-värden studentens lösningar ger i intervallet [−4π, 4π], så alla korrekta
skrivsätt godkänns (t.ex. 7π/4 + k2π i stället för −π/4 + k2π, eller ±π/4 + 2kπ).
Andragradsekvationer i mallarna löses med kvadratkomplettering.

## Mallar, rationella uttryck

| Mall | Nivå | Exempel |
| --- | --- | --- |
| Gemensam faktor | 1 | (4x + 36)/(x² + 9x) |
| Konjugatregeln | 1 | (x² − 4)/(x − 2) |
| Kvadreringsregeln | 1 | (x² − 10x + 25)/(x − 5) |
| Kvadratkomplettering | 2 | (x² − 3x − 10)/(x² − 25) |
| Utbrytning och flera regler | 2 | (2x² − 6x − 20)/(x² − 25) |
| Addition och subtraktion | 3 | 1/(x − 2) − 4/(x² − 4) |

## Köra

```sh
cd app
python3 kap07.py                 # skriv ut en exempeluppgift per mall
python3 test_kap07.py 500        # testa 500 uppgifter per mall (kräver sympy)
python3 test_kap08.py 500
python3 test_rationella.py 2000
```

Webbsidan måste öppnas via en webbserver (inte som fil), från projektets rotmapp så att
prompten i `prompter/` hittas:

```sh
cd ..                       # projektets rotmapp
python3 -m http.server 8000
# öppna http://localhost:8000/app/
```

## Att göra innan studenter använder den

- Läraren granskar stegen i varje mall (ordning, ordval, notation).
- Kapitel 7: bekräfta att derivata är förbjuden och hur inversen ska bestämmas
  (se [ANPASSA] i `prompter/kap07_funktionsbegreppet.md`).
- Kapitel 8: bekräfta om räknare får användas för närmevärden
  (se [ANPASSA] i `prompter/kap08_elementara_funktioner.md`). Några mallar har få
  varianter (trigonometrisk ekvation, arcus, hjälpvinkel: ca 25 var).
- Svaren på de öppna frågorna i prompten: förutsättningar, addition/subtraktion.
  (Pq-formeln är förbjuden i hela kursen, bekräftat dec 2026.)
- Mallen för addition och subtraktion har få varianter (24); bygg ut med fler former.
- Lås Pyodide-versionen eller lägg filerna lokalt om CDN inte får användas.
