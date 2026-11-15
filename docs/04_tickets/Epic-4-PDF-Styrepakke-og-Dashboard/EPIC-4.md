# EPIC-4: PDF-styrepakke og Dashboard-visning

## Tittel og Forretningsverdi
**Tittel:** PDF-styrepakke og Dashboard-visning  
**Forretningsverdi:** En daglig leder trenger å se kontrollstatus, deterministiske nøkkeltall og KI-ledelsesnotat oversiktlig i nettleseren, samt kunne laste ned en profesjonell, utskriftsklar PDF-styrepakke for styremøtet. Ved å generere PDF-en 100 % in-memory (`io.BytesIO`) og tilby innebygde eksempeldatasett (Grønn sti og Rød sti) rett i grensesnittet, sikres både datasikkerhet (ingen løse rapportfiler på disk) og umiddelbar verifiserbarhet for sensor.

## Scope
**Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)**  
*Kravkobling i PRD:* FR-4.1, FR-4.2, NFR-2.1, NFR-3.1, NFR-4.1

## Tilhørende User Stories
1. [STORY-4.1: Nedlasting av PDF-styrepakke i minnet og MVP-dashboard](STORY-4.1-In-Memory-PDF-Styrepakke-og-Dashboard.md)
