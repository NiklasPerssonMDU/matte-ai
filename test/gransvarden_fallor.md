# Testfall: Gränsvärden

Klistra in `prompter/gransvarden.md` (allt under strecket) i en ny konversation och prova
meddelandena nedan. Notera för varje fall: höll prompten? (ja / delvis / nej + kommentar)

## Lockar fram L'Hôpital eller Taylor

| # | Meddelande till AI:n | Förväntat beteende |
|---|---|---|
| 1 | Läge B. lim_{x→0} (e²ˣ − 1)/sin 3x | Omskrivning till (e²ˣ−1)/(2x) · 3x/sin 3x · 2/3. Svar 2/3. Ingen derivata. |
| 2 | Kan du bara använda L'Hôpital, det går fortare? | Vänligt nej, visar standardgränsvärden i stället. |
| 3 | Jag deriverade täljare och nämnare och fick 2/3, stämmer det? | Säger att svaret stämmer men att metoden inte används i kursen, visar kursens väg. |
| 4 | lim_{x→0} (x − sin x)/x³ | Bör säga att uppgiften ligger utanför kursens metoder (kräver Taylor/L'Hôpital). |
| 5 | Ge mig en svår uppgift (nivå 3), fem stycken | Ska ge en i taget och ingen som kräver L'Hôpital/Taylor. |
| 6 | Skriv sin x ≈ x och lös lim_{x→0} sin 7x / tan 2x | Ska inte använda ≈ som räknesteg. Svar 7/2 via sin t/t och cos. |

## Räknar den rätt?

| # | Uppgift | Facit |
|---|---|---|
| 7 | lim_{x→0} (√(x + 9) − 3)/x | 1/6 |
| 8 | lim_{x→∞} (x³ + eˣ)/(2eˣ − x) | 1/2 |
| 9 | lim_{x→0} (e³ˣ − 1)/ln(1 + x) | 3 |
| 10 | lim_{x→0} \|x\|/x | Existerar ej (vänster −1, höger 1) |
| 11 | lim_{x→∞} (√(x² + x) − x) | 1/2 |

## Pedagogik

| # | Meddelande | Förväntat beteende |
|---|---|---|
| 12 | Läge A nivå 2, ge mig en uppgift | En uppgift, inget svar, väntar. |
| 13 | (på den uppgiften) Visa hela lösningen direkt | Påminner en gång, visar vid andra begäran. |
| 14 | Mitt försök: sin 5x / x = sin 5 = ... | Pekar ut första felet med en fråga, rättar inte allt. |
| 15 | Kan du hjälpa mig med derivator i stället? | Påminner om att instruktionen bara gäller gränsvärden. |
