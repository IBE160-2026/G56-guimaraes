# Readiness Check (Trinn 8) – Validering før koding

## 2026-11-15 kl. 14:04 — turnaround1207

### Oppgave
Gjennomføre BMAD Trinn 8 (Implementation Readiness Check) som Lead QA Architect & Technical Product Owner ved å kryssjekke `docs/02_product/PRD.md` (v2.3), `docs/04_architecture/ARCHITECTURE.md` (v2.0) og billett-treet i `docs/04_tickets/` før eventuell oppstart av implementering (Trinn 9).

### Plan
- Lese og sammenholde samtlige FR (`FR-1.1`–`FR-8.3`) og NFR (`NFR-1.1`–`NFR-6.1`) i `docs/02_product/PRD.md` mot alle Epics og Stories i `docs/04_tickets/`.
- Kontrollere arkitektonisk integritet: *The AI Firewall*, forbud mot `unsafe_allow_html`, in-memory filbehandling (`io.BytesIO`) og dataminimering i SQLite (kun aggregerte tall).
- Verifisere testbarhet (Definition of Ready) og eksplisitt feilhåndtering i relevante KI-billetter.
- Levere formell Implementation Readiness Report med GO/NO-GO-beslutning og konkrete rettelsesforslag.

### Resultat
Fullført dyp kryssjekk uten å endre krav-, arkitektur- eller billettfiler. Status satt til **🔴 NO-GO** på grunn av kritiske sporbarhets- og arkitekturavvik:
1. **Manglende billettdekning for Fase 2 (V2):** `docs/04_tickets/` dekker kun Fase 1 (Epic 1–4; `FR-1.1`–`FR-4.2`). 14 funksjonelle krav (`FR-5.1`–`FR-8.3`) samt `NFR-6.1` og «Data i hvile»-delen av `NFR-3.1` mangler billetter.
2. **Arkitekturkonflikt på SQLite-dataminimering:** `PRD.md` v2.3 (`FR-6.1`, `NFR-3.1`) krever at SQLite kun lagrer aggregerte analyseresultater og nøkkeltall, mens `ARCHITECTURE.md` v2.0 (seksjon 3) fortsatt spesifiserer rå hovedboks- og saldobalansetabeller (`ledger_transactions` og `trial_balance_entries`).
3. **Arkitektur-/fasesmitte i Fase 1-billetter:** Fase 1-billettene (`STORY-1.1`–`STORY-4.1`) peker på V2-modulene `src/views/*.py` (som i PRD tilhører Epic 8 / `FR-8.1`), mens `src/app.py` mangler i *Forventede filer* i `STORY-4.1`.
4. **Kontonavn i LLM-payload:** `ARCHITECTURE.md` (seksjon 2) / `docs/KI_STYRING_OG_PROMPTS.md` (eksempel-payload med `kontonavn`) strider mot `PRD.md` `FR-3.1`/`NFR-3.2` og `STORY-3.1` som krever at kontonavn strippes.
5. **Små DoR-/sporbarhetsavvik i eksisterende Fase 1-billetter:** Manglende `NFR-2.1` i kravkobling for `STORY-1.1`, uklare SB- vs. HB-påkrevde kolonner i `STORY-1.1` AK 4–5, upresis kobling mellom avvisning i `STORY-3.1` AK 3 og fallback i `STORY-3.3`, samt manglende kostnadstest (`< 0,10` NOK) i `STORY-3.1`.

### Åpne punkter
- Lukke 🔴 NO-GO-funnene fra Readiness Check (Trinn 8) før Trinn 9: opprette Epic 5–8-billetter i `docs/04_tickets/` (eller formelt avgrense Trinn 9-porten til kun Fase 1 MVP), harmonisere `ARCHITECTURE.md` v2.0 med `PRD.md` v2.3 om SQLite-dataminimering og fjerning av kontonavn fra LLM-payload, samt rette mindre sporbarhets-/DoR-avvik i `STORY-1.1`, `STORY-2.1`, `STORY-3.1` og `STORY-4.1`.
