---
name: ui-testaus
description: 'Testaa sovelluksen web-käyttöliittymän selaimella. Käytä kun käyttöliittymää on muutettu tai kun pyydetään testaamaan käyttöliittymä.'
---
1. Varmista, että olet projektin juuressa.
2. Käynnistä sovellus komennolla `uv run --project . python src/web.py`.
3. Sovellus toimii osoitteessa http://127.0.0.1:5000.
4. Varmista, että sovellus on käynnissä ennen selaintestausta.
5. Käytä testaukseen Playwright MCP:tä.
6. Avaa osoite http://127.0.0.1:5000.
7. Testaa kaikki kolme pelimuotoa:
   - Pelaaja vastaan pelaaja
   - Tavallinen tekoäly
   - Parannettu tekoäly
8. Testaa pelin päättyminen, kun pelaajalla on vähintään kolme voittoa ja kahden voiton johto.
9. Testaa, että peli jatkuu tilanteessa, jossa kahden voiton johto ei vielä täyty.
10. Testaa uuden pelin aloittaminen.
11. Testaa pelin lopettaminen.
12. Testaa virheellisen syötteen käsittely.
13. Tarkista, että pisteet päivittyvät oikein.
14. Älä muuta sovelluksen koodia testauksen aikana.

## Raportointi
- Raportoi lopuksi kaikki testatut tilanteet.
- Kerro jokaisen testin kohdalla, onnistuiko se vai epäonnistuiko se.
- Listaa havaitut ongelmat ja virheet.
- Kerro lopuksi, vaikuttaako sovellus toimivan niin kuin pitää.