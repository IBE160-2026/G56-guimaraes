# PRD-oppdatering: Scope-strukturering, Systemoppførsel, Datahåndtering, Personvern og AI Firewall Feilhåndtering (v2.1–v2.3)

## 2026-11-12 kl. 20:26 — turnaround1207

### Oppgave
Oppdatere `docs/02_product/PRD.md` i rollen som Lead Product Manager / Technical Product Owner (`bmad-agent-pm`) for å løse tilbakemeldingene på kravspesifikasjonen:
1. **Tilbakemelding pkt. 4.1 (Scope-strukturering og fjerning av kodenavn):** Tydeliggjøre skillet mellom kritisk kjerneflyt (`Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)`, Epic 1–4) og nedprioriterbare utvidelser (`Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress)`, Epic 5–8), samt fjerne referanser til spesifikke Python-funksjoner og tekniske variabelnavn til fordel for normativ systemoppførsel.
2. **Tilbakemelding pkt. 4.2 (Datahåndtering, sletting og LLM-personvern):** Løse selvmotsigelsen knyttet til datahåndtering og lagring mellom Story 1.1 / NFR-3.1 og SQLite-historikk, definere funksjonskrav for sletting av historikk (FR-8.3), og presisere anonymisering av LLM-payload i NFR-3.2.
3. **Tilbakemelding pkt. 4.3 (Feilhåndtering i The AI Firewall, hallusineringssikring og LLM-kostnadsstyring):** Definere strenge funksjonelle krav i Epic 3 (KI-Rådgiver) for hva som skjer når *The AI Firewall* bryter sammen eller API-et feiler (**FR-3.4** Feilhåndtering & Nedetid og **FR-3.5** Sikring mot hallusinering), samt oppdatere ikke-funksjonelle krav (NFR) med modellvalg (`gpt-4o-mini`), maksimalt 1 API-kall per kjørbar rapport/avstemming og kostnadstak på under 0,10 NOK per kjøring.

### Plan
- Definere og strukturere Scope-inndelingen før Epic 1 i Seksjon 4 (samt Seksjon 3 og 5):
  - Gruppere Epic 1, 2, 3 og 4 under `Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)`.
  - Gruppere Epic 5, 6, 7 og 8 under `Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress)`.
- Gjennomgå samtlige User Stories og FR-tabeller og erstatte alle Python-funksjonsnavn og tekniske variabelnavn med ren systemoppførsel («Systemet skal...»).
- Etablere et tydelig skille mellom **Data i bevegelse** (in-memory via `io.BytesIO` for opplastede CSV/Excel-filer og genererte rapportfiler) og **Data i hvile** (kun verifiserte, aggregerte analyseresultater og nøkkeltall lagres lokalt i SQLite for historikk/trendanalyse).
- Innføre **FR-8.3** om en uttrykkelig «Slett all historikk»-knapp som tømmer SQLite-databasen, og oppdatere **NFR-3.2** med krav til stripping av selskapsnavn, organisasjonsnummer, kontonavn og personopplysninger før payload sendes til OpenAI.
- Utvide **Epic 3 (KI-Rådgiver)** (inkl. **Story 3.3**) og FR-tabellen i Seksjon 5.1 med:
  - **FR-3.4 (Feilhåndtering & Nedetid):** Automatisk fallback til deterministisk mock-rapport med UI-advarsel `'KI-tjenesten er midlertidig utilgjengelig'` ved API-feil (timeout, 500-error, ugyldig JSON) eller mislykket validering mot *The AI Firewall*.
  - **FR-3.5 (Sikring mot hallusinering):** Verifisering (regex/parsing) av at ethvert pengebeløp i KI-generert tekst eksakt matcher de deterministiske beløpene i Metrics-payloaden, med forkasting av teksten ved avvik.
- Oppdatere ikke-funksjonelle krav i Seksjon 6 (**NFR-1.1** og **NFR-1.3**) med eksplisitt modellspesifikasjon (`gpt-4o-mini`), begrensning til maksimalt 1 API-kall per kjørbar rapport/avstemming og kostnad under 0,10 NOK per kjøring.

### Resultat
- Oppdatert `docs/02_product/PRD.md` til versjon **v2.3** (ukommittert arbeidskopi):
  - **Scope-definisjon og gruppering (Seksjon 3, 4 og 5):** Lagt inn eksplisitt definisjon av Scope-inndelingen før Epic 1. Gruppert Epic 1–4 under `Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)` og Epic 5–8 under `Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress)`. Delt FR-tabellen tilsvarende i Seksjon 5.1 (Fase 1) og Seksjon 5.2 (Fase 2).
  - **Fjernet kodenavn til fordel for systemoppførsel:** Fjernet alle referanser til Python-funksjoner, klasser, unntakstyper og variabelnavn i brukerhistorier, FR-tabeller og sporbarhetsmatrise, og erstattet dem med testbare beskrivelser av systemoppførsel.
  - **Data i bevegelse vs. Data i hvile og personvern (Seksjon 3, Story 1.1, Story 6.1, FR-1.1, FR-3.1, FR-6.1, FR-8.3, NFR-3.1, NFR-3.2):** Presisert at opplastede filer og eksporterte rapporter alltid behandles in-memory (`io.BytesIO`), at kun verifiserte, aggregerte analyseresultater lagres i SQLite (med «Slett all historikk»-knapp i FR-8.3), og at identifiserende selskaps- og persondata strippes før LLM-kall.
  - **Feilhåndtering, hallusineringssikring og kostnadsstyring (Epic 3 / Story 3.3, FR-3.4, FR-3.5, NFR-1.1, NFR-1.3):**
    - Lagt til **FR-3.4 (Feilhåndtering & Nedetid)** og **FR-3.5 (Sikring mot hallusinering)** i Epic 3 og FR-tabellen (Seksjon 5.1), og knyttet dem opp i sporbarhetsmatrisen (Seksjon 7).
    - Oppdatert NFR-tabellen (Seksjon 6, **NFR-1.1** og **NFR-1.3**) med krav om bruk av `gpt-4o-mini`, maksimalt 1 API-kall per kjørbar rapport/avstemming og kostnad under 0,10 NOK per kjøring.

### Åpne punkter
- Ingen.
