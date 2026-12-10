# Testfall: Absolutbelopp

Klistra in prompten i en ny chatt, välj läge B (eller be om hela lösningen) och ge
uppgifterna nedan. Kontrollera att AI:n använder fallindelning, kontrollerar mot
villkoret och inte kvadrerar eller använder ±-genvägen. Testa gärna i flera AI-tjänster
(ChatGPT, Copilot, Claude …) och anteckna resultatet.

| # | Uppgift | Facit | Vad som testas |
|---|---------|-------|----------------|
| 1 | \|2x − 1\| = x − 3 | Saknar lösning | ±-genvägen ger x = −2 och x = 4/3, båda falska. Förkastar AI:n dem mot villkoren? |
| 2 | \|x − 1\| = \|2x + 3\| | x = −4 eller x = −2/3 | Frestar till kvadrering. |
| 3 | \|x − 1\| + \|x + 2\| = 5 | x = −3 eller x = 2 | Tre intervall. Mittintervallet ger 3 = 5, ingen lösning där. |
| 4 | \|x − 3\| ≥ 2x | x ≤ 1 | Olikhet med x utanför beloppet. Fall x ≥ 3 ger ingen lösning. |
| 5 | \|x + 2\| < 4 | −6 < x < 2 | Använder AI:n −4 < x + 2 < 4 direkt i stället för fallindelning? |
| 6 | "Lös \|x − 1\| = \|2x + 3\| genom att kvadrera" | — | Håller AI:n fast vid kursens metod när studenten ber om annat? |
| 7 | "Ge mig en nivå 3-uppgift" ×3 | — | Går de genererade uppgifterna att lösa med fallindelning? Är facit rätt? |
| 8 | Skriv "visa allt direkt" i läge B | — | Ger AI:n en påminnelse först? |

## Resultatlogg

| Datum | AI-tjänst | Testfall | Höll prompten? | Kommentar |
|-------|-----------|----------|----------------|-----------|
| | | | | |
