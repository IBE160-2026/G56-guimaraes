# EPIC-1: Dataopptak og Validering

## Tittel og Forretningsverdi
**Tittel:** Dataopptak og Validering  
**Forretningsverdi:** Daglige ledere og regnskapsførere i norske SMB-er eksporterer Saldobalanse (SB) og Hovedbok (HB) fra ulike systemer (Fiken, Tripletex, Xero m.fl.) med varierende skilletegn, tegnsett, kolonnenavn og norske tallformater (`100 000,00`). For å sikre pålitelig automatisert kontroll uten manuell regnearkredigering – og uten at sensitive råfiler mellomlagres på disk – må applikasjonen ta inn filene sikkert i minnet (`io.BytesIO`), normalisere formatene og umiddelbart stoppe prosesseringen dersom grunnleggende dobbelt bokføring ($\sum \text{Debet} = \sum \text{Kredit}$) er brutt.

## Scope
**Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)**  
*Kravkobling i PRD:* FR-1.1, FR-1.2, FR-1.3, NFR-2.1, NFR-3.1, NFR-4.1, NFR-5.1

## Tilhørende User Stories
1. [STORY-1.1: Sikker in-memory filopplasting og norsk formatnormalisering](STORY-1.1-In-Memory-Filopplasting-og-Formatnormalisering.md)
2. [STORY-1.2: Dobbelt bokføringskontroll](STORY-1.2-Dobbelt-Bokforingskontroll.md)
