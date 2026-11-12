# PRD-oppdatering: Datahåndtering, lagringspolicy og LLM-personvern (v2.1)

## 2026-11-12 kl. 20:11 — turnaround1207

### Oppgave
Oppdatere `docs/02_product/PRD.md` i rollen som Lead Product Manager (`bmad-agent-pm`) for å løse selvmotsigelsen knyttet til datahåndtering og lagring (Tilbakemelding pkt. 4.2) mellom Story 1.1 / NFR-3.1 og seksjon 3.1b, definere funksjonskrav for sletting av historikk (FR-8.3), presisere anonymisering av LLM-payload i NFR-3.2, og sikre at kravene er formulert normativt.

### Plan
- Kartlegge alle berørte områder i `docs/02_product/PRD.md` (seksjon 2.3, 3.1/3.1b, Story 1.1, Story 3.1, Story 6.1, Story 8.1, FR-tabellen og NFR-tabellen).
- Etablere et krystallklart skille mellom **Data i bevegelse** (in-memory via `io.BytesIO` for opplastede CSV/Excel-filer og genererte rapportfiler) og **Data i hvile** (kun verifiserte, aggregerte analyseresultater og nøkkeltall lagres lokalt i SQLite for historikk/trendanalyse).
- Innføre **FR-8.3** om en uttrykkelig «Slett all historikk»-knapp som tømmer SQLite-databasen.
- Oppdatere **NFR-3.2** (samt FR-3.1 og Story 3.1) med uttrykkelig krav om at kun aggregerte nøkkeltall og prosentvise avvik sendes til OpenAI, og at selskapsnavn, organisasjonsnummer, kontonavn og personopplysninger skal strippes før payload sendes til LLM.
- Omskrive kravformuleringene i `docs/02_product/PRD.md` til normativt språk («Systemet skal...» / «Applikasjonen skal...») fremfor beskrivelse av kodeimplementasjon.

### Resultat
- Oppdatert `docs/02_product/PRD.md` til versjon **v2.1** (ukommittert arbeidskopi):
  - **Data i bevegelse (Seksjon 3.1, 3.1b, Story 1.1, FR-1.1, NFR-3.1):** Presisert at opplastede CSV/Excel-filer alltid behandles in-memory (`io.BytesIO`) av sikkerhetshensyn uten diskskriving av råfiler.
  - **Data i hvile (Seksjon 3.1b, Story 6.1, FR-6.1, NFR-3.1):** Presisert at kun verifiserte, aggregerte analyseresultater og nøkkeltall lagres lokalt i SQLite for historikk- og trendanalyse.
  - **Sensitiv data / Sletting (Seksjon 3.1b, Story 8.1, FR-8.3, Sporbarhetsmatrise):** Definert uttrykkelig funksjonskrav **FR-8.3** om at brukeren skal ha en «Slett all historikk»-knapp som tømmer SQLite-databasen.
  - **LLM Payload / Personvern (Story 3.1, FR-3.1, NFR-3.2):** Lagt inn ordrett normativt krav i NFR-3.2 om at kun aggregerte nøkkeltall og prosentvise avvik sendes til OpenAI, og at selskapsnavn, organisasjonsnummer, kontonavn og personopplysninger skal strippes før payload sendes til LLM.
  - **Normativt kravspråk:** Gjennomgått og omskrevet kravene i seksjon 2.3, 3.1, 3.1b, 4, 5 og 6 til normative kravformuleringer.

### Åpne punkter
- Ingen.
