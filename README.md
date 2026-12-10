# Matte_AI – övning med kursens metoder

Stöd för grundkurser i matematik på basåret vid Mälardalens universitet. Studenter använder
AI som facit, men AI löser ofta uppgifter med andra metoder än kursens. Projektet har två delar:

1. **Metodlåsta prompter** (`prompter/`): en prompt per avsnitt som studenten klistrar in i sin
   egen AI-tjänst. Den låser AI:n till kursens metoder. Testfall finns i `test/`.
2. **Övningsverktyg** (`app/`): en webbsida som genererar nya uppgifter, kontrollerar svar och
   visar lösningen steg för steg. All matematik tas fram av mallar och kontrolleras med SymPy,
   inte av en AI. Pilot: förenkling av rationella uttryck.

**Prova verktyget:** https://niklasperssonmdu.github.io/matte-ai/

Prototyp. Mallarnas lösningssteg granskas av kursens lärare innan verktyget används i kursen.

## Utveckla

Se [app/README.md](app/README.md). Kräver Python 3 och SymPy.

```sh
cd app && python3 test_rationella.py 2000
```

## Licens

Kod: MIT. Prompter, testfall och uppgiftstexter: CC BY 4.0. Se `LICENSE-innehall.md`.
