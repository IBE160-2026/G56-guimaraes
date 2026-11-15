# EPIC-2: Kryssavstemming og NS 4102-mapping

## Tittel og Forretningsverdi
**Tittel:** Kryssavstemming og NS 4102-mapping  
**Forretningsverdi:** Selv om både Saldobalanse og Hovedbok hver for seg oppfyller $\sum \text{Debet} = \sum \text{Kredit}$, kan transaksjoner mangle eller være feilført mellom dem. Ved å kryssavstemme $\text{IB} + \sum(\text{Debet}_{\text{HB}} - \text{Kredit}_{\text{HB}}) = \text{UB}$ per konto, mappe kontoer deterministisk til Norsk Standard Kontoplan (NS 4102) og beregne kjerne-nøkkeltall i Python/Pandas, får daglig leder 100 % etterprøvbare kontrollresultater og finansiell styringsinformasjon uten risiko for KI-hallusinasjoner.

## Scope
**Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)**  
*Kravkobling i PRD:* FR-2.1, FR-2.2, FR-2.3, FR-2.4, NFR-1.1, NFR-2.1, NFR-4.1, NFR-5.1

## Tilhørende User Stories
1. [STORY-2.1: Kryssavstemming mellom Hovedbok og Saldobalanse](STORY-2.1-Kryssavstemming-Hovedbok-og-Saldobalanse.md)
2. [STORY-2.2: Mapping til NS 4102 og deterministisk nøkkeltallsberegning](STORY-2.2-NS4102-Mapping-og-Nokkeltallsberegning.md)
