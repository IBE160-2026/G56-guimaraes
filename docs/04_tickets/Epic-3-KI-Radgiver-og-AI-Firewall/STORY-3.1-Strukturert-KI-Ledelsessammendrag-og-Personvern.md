# STORY-3.1: Strukturert KI-ledelsessammendrag og personvern via The AI Firewall

## Tittel
Strukturert KI-ledelsessammendrag og personvern via The AI Firewall

## Brukerhistorie
* **Som en:** Daglig leder
* **Ønsker jeg:** Et strukturert ledelsesnotat på norsk (CFO-tone) med hovedkonklusjon, lønnsomhetsanalyse, likviditetsvurdering, revisors avstemmingsnotat, faresignaler og prioritert tiltaksliste, uten at sensitiv selskaps- eller transaksjonsdata sendes til ekstern språkmodell
* **Slik at:** Jeg får en profesjonell ledelseskommentar samtidig som personvern, tallintegritet og kostnadskontroll er ivaretatt.

## Beskrivelse
Implementer grensesnittet mellom den deterministiske kjernen og språkmodellen (`src/llm_integration.py`) strengt avgrenset av *The AI Firewall*:
* Definer Pydantic v2-skjemaet `ManagementCommentary` for strukturert LLM-utdata (hovedkonklusjon, lønnsomhetsanalyse, likviditetsvurdering, revisors avstemmingsnotat, faresignaler, prioritert tiltaksliste).
* Bygg en anonymisert payload-bygger som stripper selskapsnavn, organisasjonsnummer, kontonavn, enkelttransaksjoner og personopplysninger før kall til OpenAI, slik at kun aggregerte nøkkeltall, avstemmingsstatus og prosentvise avvik sendes.
* Konfigurer OpenAI Structured Outputs mot modellen `gpt-4o-mini` med maksimalt 1 API-kall per kjørbar rapport/avstemming (ingen automatiske retry-løkker, kostnad $< 0,10$ NOK per kjøring).
* Implementer ettervalidering (Post-Validation Guard) som sikrer at generert tekst aldri kan friskmelde et regnskap der den deterministiske kryssavstemmingen har avdekket avvik.

**Forventede filer som opprettes eller endres:**
* `src/llm_integration.py`
* `src/views/ai_advisor_and_export.py`
* `tests/test_reporting.py`

## Tekniske restriksjoner
* **The AI Firewall (Ingen matte i LLM):** LLM-en skal aldri få rådata eller bli bedt om å summere eller beregne tall.
* **Personvern & Payload:** Selskapsnavn, organisasjonsnummer, kontonavn, bilagsbeskrivelser og personopplysninger skal være 100 % strippet fra utgående LLM-payload.
* **Modell og kostnadstak:** Kun `gpt-4o-mini` via OpenAI Structured Outputs (`ManagementCommentary`), maks 1 API-kall per rapportkjøring, beregnet kostnad $< 0,10$ NOK.
* **Hemmeligheter:** API-nøkkel skal aldri logges eller lagres i kildekode/versjonskontroll.

## Akseptansekriterier (Testbare)
*Kravkobling: FR-3.1, FR-3.2, NFR-1.1, NFR-1.3, NFR-3.2*

1. **Anonymisert payload:** Gitt et regnskap med selskapsnavn, organisasjonsnummer, kontonavn og råtransaksjoner, skal den serialiserte payloaden som bygges for LLM utelukkende inneholde aggregerte nøkkeltall, prosentvise avvik og avstemmingsstatus – og være fri for selskapsnavn, org.nr., kontonavn og enkeltbilag.
2. **Pydantic-validering:** Gitt en respons fra LLM (mocked eller live), skal utdata valideres strengt mot `ManagementCommentary`-skjemaet.
3. **Konsistensvakt (Post-Validation Guard):** Gitt at deterministisk kryssavstemming har `is_reconciled=False`, og LLM-responsen forsøker å friskmelde regnskapet i hovedkonklusjonen eller avstemmingsnotatet, skal ettervalideringen avvise eller korrigere responsen slik at avviksstatusen aldri motsies.
4. **Maks 1 API-kall:** Ved kjøring i live-modus skal OpenAI-klienten kalles nøyaktig 1 gang per rapportgenerering (ingen automatiske retries).
