# STORY-3.3: Feilhåndtering, nedetids-fallback og sikring mot hallusinering i The AI Firewall

## Tittel
Feilhåndtering, nedetids-fallback og sikring mot hallusinering i The AI Firewall

## Brukerhistorie
* **Som en:** Daglig leder
* **Ønsker jeg:** At systemet automatisk verifiserer alle pengebeløp i KI-teksten mot de deterministiske nøkkeltallene og faller trygt tilbake til en deterministisk mock-rapport med tydelig varsling dersom OpenAI-API-et feiler eller *The AI Firewall*-valideringen bryter sammen
* **Slik at:** Applikasjonen aldri krasjer eller presenterer hallusinerte tall for styret.

## Beskrivelse
Implementer robuste forsvarsmekanismer i `src/llm_integration.py` for feilhåndtering og hallusineringssikring:
* **Sikring mot hallusinering (FR-3.5):** Bygg en deterministisk verifiseringsfunksjon (regex/parsing) som skanner all KI-generert tekst i `ManagementCommentary` for pengebeløp og kontrollerer at ethvert nevnt beløp eksakt matcher ett av de deterministiske beløpene i Metrics-payloaden (innenfor dokumentert format/avrunding). Ved avvik skal KI-teksten forkastes.
* **Feilhåndtering og nedetids-fallback (FR-3.4):** Fang opp alle feil fra OpenAI-kallet (timeout, HTTP 500, nettverksfeil, ugyldig JSON, Pydantic `ValidationError`) samt avslag fra *The AI Firewall* (hallusinerte beløp eller selvmotsigende avstemmingsstatus). Ved slike feil skal systemet **uten å gjøre nye API-kall** automatisk falle tilbake til den deterministiske mock-rapporten og flagge en tydelig UI-advarsel: `'KI-tjenesten er midlertidig utilgjengelig'`.

**Forventede filer som opprettes eller endres:**
* `src/llm_integration.py`
* `src/views/ai_advisor_and_export.py`
* `tests/test_reporting.py`

## Tekniske restriksjoner
* **Ingen krasj og ingen retry-storm:** Ved feil i det ene API-kallet eller ettervalideringen skal applikasjonen aldri krasje og aldri sende nye API-kall (maks 1 kall totalt per kjøring).
* **Eksakt varslingstekst:** UI-advarselen ved fallback skal inneholde teksten `KI-tjenesten er midlertidig utilgjengelig` i native Streamlit (`st.warning`).
* **Deterministisk regex/parsing:** Beløpsverifiseringen skal være 100 % deterministisk i Python (`re`) og håndtere norske tallformater (f.eks. `200 000`, `110 000,00`, `200000`).

## Akseptansekriterier (Testbare)
*Kravkobling: FR-3.4, FR-3.5, NFR-1.1, NFR-1.3, NFR-4.1*

1. **API-feil og nedetids-fallback:** Gitt at OpenAI-kallet simuleres til å kaste timeout, HTTP 500-feil eller returnere ugyldig JSON, skal systemet ikke kaste uhåndtert unntak, ikke gjøre flere API-kall, returnere en gyldig deterministisk mock-rapport og sette fallback-flagg som utløser UI-advarselen `'KI-tjenesten er midlertidig utilgjengelig'`.
2. **Hallusineringssikring (avvikende pengebeløp):** Gitt at en KI-tekst inneholder et pengebeløp (f.eks. `999 999 NOK`) som ikke finnes i den deterministiske Metrics-payloaden, skal regex/parsing-kontrollen avvise teksten og automatisk falle tilbake til deterministisk mock-rapport med varselflagg.
3. **Gyldige pengebeløp godkjennes:** Gitt at en KI-tekst kun nevner pengebeløp som eksakt matcher beløpene i Metrics-payloaden, skal teksten passere verifiseringen uten fallback.
4. **UI-advarsel:** Når fallback-flagget er satt, skal Streamlit-visningen rendre `st.warning` med teksten `'KI-tjenesten er midlertidig utilgjengelig'`.
