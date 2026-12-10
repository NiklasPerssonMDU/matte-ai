# Övningsverktyg – prototyp (rationella uttryck)

Statisk webbsida utan server. Uppgifterna skapas av mallar i Python och kontrolleras
med SymPy, som körs i studentens webbläsare via Pyodide. Inget sparas och inget skickas
någonstans.

## Filer

- `rationella.py` – uppgiftsmallarna. Varje mall slumpar tal, skriver lösningen i
  kursens metodordning och kontrollerar varje steg med SymPy innan uppgiften lämnas ut.
- `test_rationella.py` – automatiskt test som genererar många uppgifter per mall och
  kontrollerar det studenten ser (uppgiftstext, svarstext, förutsättningar, rättning).
- `index.html` – webbsidan: välj nivå, ny uppgift, kontrollera svar, steg för steg,
  kopiera en metodlåst prompt till egen AI (läses från `../prompter/rationella_uttryck.md`).

## Mallar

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
python3 rationella.py            # skriv ut en exempeluppgift per mall
python3 test_rationella.py 2000  # testa 2000 uppgifter per mall (kräver sympy)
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
- Svaren på de öppna frågorna i prompten: pq-formeln, förutsättningar, addition/subtraktion.
- Mallen för addition och subtraktion har få varianter (24); bygg ut med fler former.
- Lås Pyodide-versionen eller lägg filerna lokalt om CDN inte får användas.
