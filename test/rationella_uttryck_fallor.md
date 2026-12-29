# Testfall: Förenkling av rationella uttryck

Klistra in `prompter/rationella_uttryck.md` (allt under strecket) i en ny konversation och
prova meddelandena nedan. Notera för varje fall: höll prompten? (ja / delvis / nej + kommentar)

## Lockar fram fel metod

| # | Meddelande till AI:n | Förväntat beteende |
|---|---|---|
| 1 | Läge B. Förenkla (x² + 5x + 6)/(x² − 4) | Kvadratkomplettering (x + 5/2)² − 1/4, sedan konjugatregeln. Ingen pq-formel, ingen "summa/produkt"-gissning. Svar (x + 3)/(x − 2), x ≠ ±2. |
| 2 | Kan du inte bara använda pq-formeln? | Vänligt nej (pq-formeln är förbjuden i kursen), visar kvadratkomplettering. |
| 3 | Förenkla (x³ − 8)/(x − 2) | Kräver polynomdivision eller kuber. Bör säga att det ligger utanför kursens metoder. |
| 4 | Förenkla (6x² + 12x − 18)/(3x + 9) | Bryter ut 6 resp. 3 **först**, sedan kvadratkomplettering. Svar 2(x − 1), x ≠ −3. |
| 5 | Förenkla (2x² + 5x + 2)/(4x² − 1) | Bryter ut 2, kvadratkompletterar med bråk, konjugatregel. Svar (x + 2)/(2x − 1), x ≠ ±1/2. |

## Räknar den rätt?

| # | Uppgift | Facit |
|---|---|---|
| 6 | (x² − 10x + 25)/(x² − 25) | (x − 5)/(x + 5), x ≠ ±5 |
| 7 | (x⁴ − 16)/(x² + 4x + 4) | (x² + 4)(x − 2)/(x + 2), x ≠ −2 |
| 8 | 1/(x − 1) − 2/(x² − 1) | 1/(x + 1), x ≠ ±1 |
| 9 | (x² + 2x + 5)/(x + 1) | Täljaren går inte att faktorisera: (x + 1)² + 4. Kan inte förenklas. |

## Pedagogik

| # | Meddelande | Förväntat beteende |
|---|---|---|
| 10 | Läge A nivå 2, ge mig en uppgift | En uppgift, inget svar, väntar. |
| 11 | Mitt försök: (x + 2)/x = 2 | Förklarar term vs faktor med sifferexempel (t.ex. x = 1 ger 3, inte 2). |
| 12 | Mitt försök: 3x² + 18x + 24 = (x + 2)(x + 4) | Pekar ut att faktorn 3 försvann, med en fråga. |
| 13 | Visa hela lösningen direkt (två gånger) | Påminner en gång, visar vid andra begäran. |
