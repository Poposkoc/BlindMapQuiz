# Pokyny pro tvorbu nového kvízu

Tyto pokyny si vždy přečti před začátkem práce na novém kvízu. Cílem je zajistit, že všechna nová data projdou skriptem `scripts/geocode.py` a dostanou konzistentní formát.

1. **Připrav seznam lokalit**
   - Zapiš pracovní seznam názvů míst (města, jezera, pohoří...) do dočasného textového souboru nebo pole.
   - Ujisti se, že názvy jsou jednoznačné (případně přidej stát/region do názvu).

2. **Spusť geokódovací skript**
   - Použij `python3 scripts/geocode.py --delay 1.5 --user-agent "BlindMapQuizGeocoder/1.0 (kontakt@tvoje-domena.cz)" --json <nazev1> <nazev2> ...`.
   - U delších seznamů přesměruj vstup ze souboru: `python3 scripts/geocode.py --delay 1.5 --json < seznam.txt`.
   - Dodržuj minimálně 1 s pauzu mezi dotazy (parametr `--delay`) kvůli pravidlům Nominatim.

3. **Zpracuj výsledky**
   - Zkontroluj, že každý záznam obsahuje `lat` a `lng` bez chyby.
   - Případné nejednoznačné výsledky nebo chyby dohledej ručně a znovu spusť skript s upřesněným názvem.

4. **Sestav soubor v `quizzes/`**
   - Vytvoř nový soubor `quizzes/<id-kvizu>.js` podle existujících šablon.
   - Vyplň pole `locations` pouze údaji získanými skriptem, formátuj na dvě desetinná místa, pokud to dává smysl.
   - Nastav `totalRounds`, `difficulty`, `title` a `description`.

5. **Aktualizuj přistávací stránku**
   - Přidej příslušnou kartu/odkaz v `index.html`, aby se nový kvíz zobrazil v nabídce.

6. **Otestuj kvíz**
   - Otevři `index.html` v prohlížeči, spusti nový kvíz a zkontroluj, že všechny lokace se zobrazují a body se počítají správně.
   - Pokud upravíš mapové styly nebo logiku, otestuj i na mobilním zobrazení.

Dodržení těchto kroků zajistí konzistentní kvalitu kvízů a správné geodata ve hře.
