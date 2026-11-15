# STORY-3.2: Frakoblet sensormodus (Mock KI)

## Tittel
Frakoblet sensormodus (Mock KI)

## Brukerhistorie
* **Som en:** Sensor
* **Ønsker jeg:** Å kjøre hele applikasjonen lokalt uten OpenAI API-nøkkel via en forhåndsvalgt testmodus-bryter
* **Slik at:** Jeg kan verifisere både grønn sti (balansert) og rød sti (avvik i hovedbok) helt frakoblet uten nettverkskall eller betalte tjenester.

## Beskrivelse
Implementer en komplett, deterministisk Mock KI-motor som leverer et realistisk `ManagementCommentary`-ledelsesnotat på norsk uten eksterne API-kall:
* Sett «Bruk testmodus (Mock KI)» som forhåndsvalgt standard i brukergrensesnittet, og aktiver også Mock KI automatisk dersom OpenAI API-nøkkel ikke er konfigurert.
* Generer konteksttilpasset `ManagementCommentary` basert på de deterministisk beregnede nøkkeltallene og avstemmingsstatusen:
  * **Grønn sti (avstemt):** Godkjent ledelsesnotat med konkrete nøkkeltall fra analysen og relevante tiltak.
  * **Rød sti (avvik):** Ledelsesnotat med eksplisitt advarsel i hovedkonklusjonen og konkret redegjørelse for de avdekkede kontoavvikene i revisors avstemmingsnotat.

**Forventede filer som opprettes eller endres:**
* `src/llm_integration.py`
* `src/app.py`
* `src/views/ai_advisor_and_export.py`
* `tests/test_reporting.py`

## Tekniske restriksjoner
* **Ingen nettverkskall:** Når testmodus er aktivert eller API-nøkkel mangler, skal applikasjonen ikke forsøke noen HTTP/API-kall.
* **Skjemakonsistens:** Mock-responsen skal returnere et gyldig `ManagementCommentary`-objekt med identisk datastruktur som live-modus.
* **Tallintegritet:** Alle tall som flettes inn i mock-teksten skal hentes direkte fra de deterministiske beregningene.

## Akseptansekriterier (Testbare)
*Kravkobling: FR-3.3, NFR-1.2, NFR-2.1*

1. **Offline-garanti:** Gitt at testmodus er aktivert (eller `OPENAI_API_KEY` mangler), skal rapportgenereringen fullføres uten at OpenAI-klienten instansieres eller kalles.
2. **Grønn sti:** Gitt et balansert og avstemt referansedatasett (`saldobalanse_balansert.csv`), skal Mock KI returnere et gyldig `ManagementCommentary`-objekt med positiv avstemmingsstatus og korrekte nøkkeltall.
3. **Rød sti:** Gitt et datasett med avvik mellom HB og SB, skal Mock KI returnere et gyldig `ManagementCommentary`-objekt med eksplisitt advarsel i hovedkonklusjonen og omtale av avvikene i revisors avstemmingsnotat.
4. **Ytelse:** Mock KI-generering skal fullføres på under 0,2 sekunder.
