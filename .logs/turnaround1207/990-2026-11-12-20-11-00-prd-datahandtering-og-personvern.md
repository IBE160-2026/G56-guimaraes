# PRD-oppdatering: Scope-strukturering (Fase 1 vs. Fase 2), Systemoppførsel, Datahåndtering og Personvern (v2.1–v2.2)

## 2026-11-12 kl. 20:20 — turnaround1207

### Oppgave
Oppdatere `docs/02_product/PRD.md` i rollen som Lead Product Manager (`bmad-agent-pm`) for å løse tilbakemeldingene på kravspesifikasjonen:
1. **Tilbakemelding pkt. 4.1 (Scope-strukturering og fjerning av kodenavn):** Tydeliggjøre skillet mellom kritisk kjerneflyt (`Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)`, Epic 1–4) og nedprioriterbare utvidelser (`Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress)`, Epic 5–8), samt fjerne referanser til spesifikke Python-funksjoner og tekniske variabelnavn til fordel for normativ systemoppførsel.
2. **Tilbakemelding pkt. 4.2 (Datahåndtering, sletting og LLM-personvern):** Løse selvmotsigelsen knyttet til datahåndtering og lagring mellom Story 1.1 / NFR-3.1 og SQLite-historikk, definere funksjonskrav for sletting av historikk (FR-8.3), og presisere anonymisering av LLM-payload i NFR-3.2.

### Plan
- Definere og strukturere Scope-inndelingen før Epic 1 i Seksjon 4 (samt Seksjon 3 og 5):
  - Gruppere Epic 1, 2, 3 og 4 under `Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)`.
  - Gruppere Epic 5, 6, 7 og 8 under `Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress)`.
- Gjennomgå samtlige User Stories og FR-tabeller og erstatte alle Python-funksjonsnavn (som `validate_input`, `reconcile_hb_with_sb`, `post_validate_ai_response`, `st.navigation`, `generate_management_html` m.fl.) og tekniske variabelnavn med ren systemoppførsel («Systemet skal...»).
- Etablere et tydelig skille mellom **Data i bevegelse** (in-memory via `io.BytesIO` for opplastede CSV/Excel-filer og genererte rapportfiler) og **Data i hvile** (kun verifiserte, aggregerte analyseresultater og nøkkeltall lagres lokalt i SQLite for historikk/trendanalyse).
- Innføre **FR-8.3** om en uttrykkelig «Slett all historikk»-knapp som tømmer SQLite-databasen, og oppdatere **NFR-3.2** med krav til stripping av selskapsnavn, organisasjonsnummer, kontonavn og personopplysninger før payload sendes til OpenAI.

### Resultat
- Oppdatert `docs/02_product/PRD.md` til versjon **v2.2** (ukommittert arbeidskopi):
  - **Scope-definisjon og gruppering (Seksjon 3, 4 og 5):** Lagt inn eksplisitt definisjon av Scope-inndelingen før Epic 1. Gruppert Epic 1–4 under `Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)` og Epic 5–8 under `Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress)`. Delt FR-tabellen tilsvarende i Seksjon 5.1 (Fase 1) og Seksjon 5.2 (Fase 2).
  - **Fjernet kodenavn til fordel for systemoppførsel:** Fjernet alle referanser til Python-funksjoner, klasser, unntakstyper og variabelnavn i brukerhistorier, FR-tabeller og sporbarhetsmatrise (verifisert med søk = 0 treff), og erstattet dem med testbare beskrivelser av systemoppførsel (f.eks. «Systemet skal validere at kolonnene `Konto`, `IB`, `UB`, `Debet` og `Kredit` eksisterer»).
  - **Data i bevegelse vs. Data i hvile (Seksjon 3, Story 1.1, Story 6.1, FR-1.1, FR-6.1, NFR-3.1):** Presisert at opplastede filer og eksporterte rapporter alltid behandles in-memory (`io.BytesIO`), mens kun verifiserte, aggregerte analyseresultater og nøkkeltall lagres lokalt i SQLite.
  - **Sensitiv data og LLM-personvern (FR-3.1, FR-8.3, NFR-3.2):** Definert **FR-8.3** («Slett all historikk»-knapp) og oppdatert **NFR-3.2** med krav om anonymisert LLM-payload.

### Åpne punkter
- Ingen.
