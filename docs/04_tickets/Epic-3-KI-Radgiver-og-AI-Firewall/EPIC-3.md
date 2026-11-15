# EPIC-3: KI-Rådgiver og The AI Firewall

## Tittel og Forretningsverdi
**Tittel:** KI-Rådgiver (KI-rapportering, The AI Firewall og Frakoblet Sensormodus)  
**Forretningsverdi:** En daglig leder uten egen økonomiavdeling trenger et klart, formelt ledelsesnotat på norsk som forklarer *hvorfor* tallene ser ut som de gjør og hvilke tiltak som bør prioriteres før styremøtet. Samtidig krever både personvern, kostnadskontroll og sensorveiledningen at språkmodellen aldri får se råtransaksjoner eller identifiserende selskapsdata, aldri regner selv, aldri hallusinerer pengebeløp, aldri overskrider 1 API-kall (< 0,10 NOK), faller trygt tilbake til mock ved nedetid, og kan kjøres 100 % frakoblet uten API-nøkkel.

## Scope
**Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)**  
*Kravkobling i PRD:* FR-3.1, FR-3.2, FR-3.3, FR-3.4, FR-3.5, NFR-1.1, NFR-1.2, NFR-1.3, NFR-2.1, NFR-3.2, NFR-4.1

## Tilhørende User Stories
1. [STORY-3.1: Strukturert KI-ledelsessammendrag og personvern via The AI Firewall](STORY-3.1-Strukturert-KI-Ledelsessammendrag-og-Personvern.md)
2. [STORY-3.2: Frakoblet sensormodus (Mock KI)](STORY-3.2-Frakoblet-Sensormodus-Mock-KI.md)
3. [STORY-3.3: Feilhåndtering, nedetids-fallback og sikring mot hallusinering i The AI Firewall](STORY-3.3-Feilhandtering-Fallback-og-Hallusineringssikring.md)
