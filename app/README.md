# Övningsverktyg – prototyp

Statisk webbsida utan server. Uppgifterna skapas av mallar i Python och kontrolleras
med SymPy, som körs i studentens webbläsare via Pyodide. Inget sparas och inget skickas
någonstans.

## Filer

Varje kapitel i kursboken (*Endimensionell analys*) har en egen Python-modul med mallar.
Webbsidan har en kapitelväljare. Kapitel som saknar modul visas som "kommer snart".

- `kap07.py` – kapitel 7, Funktionsbegreppet (se tabellen nedan).
- `kap08.py` – kapitel 8, Elementära funktioner (se tabellen nedan).
- `kap09.py` – kapitel 9, Gränsvärden (se tabellen nedan).
- `kap10.py` – kapitel 10, Derivator (se tabellen nedan).
- `kap12.py` – kapitel 12, Primitiva funktioner (se tabellen nedan).
- `kap13.py` – kapitel 13, Integraler (se tabellen nedan).
- `kap14.py` – kapitel 14, Användning av integraler (se tabellen nedan).
- `rationella.py` – repetition: förenkling av rationella uttryck.
- `test_kap07.py` … `test_kap14.py`, `test_rationella.py` – automatiska tester. De genererar många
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
| Samma funktion i båda leden | 3 | sin 3x = sin 2x, cos(5x + π/2) = cos x, sin(3x − π) = cos 5x | alla lösningar |
| Hjälpvinkelmetoden | 3 | √3 sin x + cos x | R·sin(x + φ) |

Trigonometriska lösningar skrivs som `x = pi/4 + k*2pi, x = -pi/4 + k*2pi`. Rättningen
jämför vilka x-värden studentens lösningar ger i intervallet [−4π, 4π], så alla korrekta
skrivsätt godkänns (t.ex. 7π/4 + k2π i stället för −π/4 + k2π, eller ±π/4 + 2kπ).
Andragradsekvationer i mallarna löses med kvadratkomplettering.

## Mallar, kapitel 9

| Mall | Nivå | Exempel | Svar |
| --- | --- | --- | --- |
| Gränsvärde genom insättning | 1 | lim_{x→2} ln(1 + x)/x | tal |
| "0/0", faktorisering | 1 | lim_{x→−2} (x² − x − 6)/(x² − 4) | tal |
| Gränsvärde då x → ±∞ | 1 | lim_{x→∞} (3x² + 1)/(2x² − x) | tal, 0 eller ±∞ |
| Konjugatuttryck | 2 | lim_{x→∞} (√(x² − 4x) − x) | tal |
| Standardgränsvärde | 2 | lim_{x→0} sin 3x/(2x), ln(1 + 3x)/ln(1 + 2x) | tal |
| Ensidiga gränsvärden | 2 | (x + 2)/(x + 1) då x → −1⁺, −1⁻ och −1 | ±∞ eller saknas |
| Jämförelse av tillväxt | 3 | lim_{x→∞} (3eˣ + x²)/(2eˣ − ln x) | tal |
| Omskrivning och variabelbyte | 3 | (1 − cos 2x)/x², ln x/(x² − 1) | tal |
| Variabel i bas och exponent | 3 | lim_{x→∞} (1 − 2/x)^(3x) | e⁻⁶ |

Svar på gränsvärden kan skrivas som tal, `oo`/`-oo` (eller ∞) och `saknas`.

## Mallar, kapitel 10

| Mall | Nivå | Exempel | Svar |
| --- | --- | --- | --- |
| Derivatans definition | 1 | f'(−2) för f(x) = 4 − 2x² | tal |
| Deriveringsregler | 1 | 2√x + 4 cos x + 4 | f'(x) |
| Tangent och normal | 1 | y = 2x³ + 3x² + x − 2 i x = −2 | y = kx + m (två fält) |
| Produkt- och kvotregeln | 2 | x² ln x, (2x + 1)/(x − 3) | f'(x) |
| Kedjeregeln | 2 | (x² + 7)³, e^(4x − 3), arctan 2x | f'(x) |
| Stationära punkter | 2 | −x³ + 3x² + 24x + 4, x²eˣ | max, min, terrass (listor) |
| Implicit derivering | 3 | y' i (1, 1) på 2x² + 3y² = 5 | tal |
| Största och minsta värde | 3 | −x³ + 3x − 3 på [−1, 0] | två tal |
| Asymptoter | 3 | (x² − 3x − 1)/(x − 4) | x = d och y = kx + m |

Derivator godkänns i vilken form som helst som är lika med facit (kontrolleras
symboliskt och numeriskt).

## Mallar, kapitel 12 (Primitiva funktioner)

| Mall | Nivå | Exempel | Svar |
| --- | --- | --- | --- |
| Elementära primitiver | 1 | ∫ (4x³ − 6/x² + 5√x) dx | F(x) + C |
| Linjär inre funktion | 1 | ∫ cos(3x + 4) dx | F(x) + C |
| Variabelbyte | 2 | ∫ 20x(x² + 4)⁴ dx, ∫ sin x/(3 + cos x) dx | F(x) + C |
| Partialintegration | 2 | ∫ (2x + 1)e^(3x) dx | F(x) + C |
| Partialintegration med ln och arctan | 2 | ∫ x³ ln x dx, ∫ arctan 2x dx | F(x) + C |
| Partialbråk | 2 | ∫ (2x − 20)/(x² − 2x − 8) dx | F(x) + C |
| Polynomdivision och dubbelrot | 3 | ∫ (x³ − 12x − 22)/(x² − 2x − 8) dx | F(x) + C |
| Andragradsnämnare (arctan) | 3 | ∫ (4x − 4)/(x² − 4x + 13) dx | F(x) + C |
| Trigonometriska potenser | 3 | ∫ 3cos³x dx, ∫ sin²2x dx | F(x) + C |
| Rotuttryck | 3 | ∫ (2x + 4)/√(x + 3) dx | F(x) + C |

En primitiv funktion rättas genom att svaret deriveras och jämförs med integranden
(symboliskt och numeriskt). Saknas + C godkänns svaret med en påminnelse; ln x där det
ska vara ln|x| ger en uppmaning att skriva absolutbelopp.

## Mallar, kapitel 13 (Integraler)

| Mall | Nivå | Exempel | Svar |
| --- | --- | --- | --- |
| Insättningsformeln | 1 | ∫₋₁¹ (4x³ − 9x²) dx | tal |
| Integral och area | 1 | ∫₋₂³ (x² + x − 2) dx och arean | två tal |
| Analysens huvudsats | 2 | d/dx ∫ from sin x to 2 of cos(t²) dt | derivata |
| Variabelbyte med gränser | 2 | ∫₀¹ x(x² + 3)⁴ dx | tal |
| Partialintegration med gränser | 2 | ∫₀^π x sin x dx | tal |
| Generaliserad integral till ∞ | 2 | ∫₁^∞ 6/x⁴ dx | tal eller divergent |
| Obegränsad integrand | 3 | ∫₀⁹ 3/√x dx, ∫₀¹ ln x dx | tal eller divergent |
| Jämförelse | 3 | ∫₁^∞ 1/(x² + 3x) dx | konvergent/divergent |
| Partialbråk och arctan | 3 | ∫₃⁶ 3/(x² + x − 2) dx | tal |

## Mallar, kapitel 14 (Användning av integraler)

| Mall | Nivå | Exempel | Svar |
| --- | --- | --- | --- |
| Area mellan kurva och x-axeln | 1 | y = −x² + x | tal |
| Rotationsvolym kring x-axeln | 1 | y = 2√x, 0 ≤ x ≤ 3 | tal |
| Area mellan två kurvor | 2 | y = 2x − 2 och y = x² + x − 2 | tal |
| Rotationsvolym kring y-axeln | 2 | y = 4x − 2x², rörformeln | tal |
| Volym med skivformeln | 2 | kvadratiska tvärsnitt med sidan 1 − x² | tal |
| Kurvor som byter plats | 3 | y = x² och y = 3x för 0 ≤ x ≤ 4 | tal |
| Kurvlängd | 3 | y = (2/3)x^(3/2), y = x²/8 − ln x | tal |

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
python3 test_kap09.py 300
python3 test_kap10.py 300
python3 test_kap12.py 200
python3 test_kap13.py 200
python3 test_kap14.py 200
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
