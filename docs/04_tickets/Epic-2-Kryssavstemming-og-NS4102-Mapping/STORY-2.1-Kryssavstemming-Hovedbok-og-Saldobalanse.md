# STORY-2.1: Kryssavstemming mellom Hovedbok og Saldobalanse

## Tittel
Kryssavstemming mellom Hovedbok og Saldobalanse ($\text{IB} + \Delta \text{HB} = \text{UB}$)

## Brukerhistorie
* **Som en:** Daglig leder
* **Ønsker jeg:** At systemet automatisk kontrollerer at $\text{IB} + \sum(\text{Debet}_{\text{HB}} - \text{Kredit}_{\text{HB}}) = \text{UB}$ for samtlige kontoer på tvers av Saldobalanse (SB) og Hovedbok (HB)
* **Slik at:** Feilkonteringer eller manglende bilag avdekkes med kontonummer og eksakt avviksbeløp før styremøtet.

## Beskrivelse
Implementer deterministisk kryssavstemming mellom Hovedbok og Saldobalanse:
* Aggreger netto hovedboksbevegelse ($\sum \text{Debet} - \sum \text{Kredit}$) per konto fra HB.
* Utfør en fullstendig ytre kobling (outer join) av kontolister mellom SB og aggregert HB, slik at kontoer som kun finnes i én av kildene (f.eks. en konto med bevegelse i HB som mangler i SB, eller en SB-konto uten HB-bevegelse) alltid fanges opp.
* Beregn forventet utgående balanse ($\text{IB} + \text{netto HB-bevegelse}$) og sammenlign mot faktisk $\text{UB}$ fra SB.
* Flagg alle kontoer der $|\text{beregnet UB} - \text{faktisk UB}| > 0,01$ NOK i en strukturert avviksoversikt med kontonummer, kontonavn, IB, netto HB-bevegelse, beregnet UB, faktisk UB og avviksbeløp.

**Forventede filer som opprettes eller endres:**
* `src/compliance_engine.py`
* `src/views/upload_and_control.py`
* `tests/test_compliance.py`

## Tekniske restriksjoner
* **The AI Firewall:** Ingen LLM-kall tillatt; all avstemming skal være 100 % deterministisk i Pandas.
* **Avrundingstoleranse:** Avvikskontrollen skal bruke toleranse `0.01` NOK.
* **Kontodekning:** Full outer join mellom SB- og HB-kontoer er påkrevd slik at ingen kontoer faller utenfor kontrollen.

## Akseptansekriterier (Testbare)
*Kravkobling: FR-2.1, FR-2.2, NFR-2.1, NFR-4.1*

1. **Fullstendig avstemming (Grønn sti):** Gitt det balanserte referansedatasettet i `data/sample/` (`saldobalanse_balansert.csv` og tilhørende hovedbok), skal kryssavstemmingen returnere status «avstemt» med `0` avvikende kontoer.
2. **Avviksdeteksjon (Rød sti):** Gitt et datasett der én eller flere kontoer har $|\text{IB} + \Delta \text{HB} - \text{UB}| > 0,01$ NOK, skal systemet markere regnskapet som «ikke avstemt», oppgi nøyaktig antall avvikende kontoer og returnere en avvikstabell med `Konto`, `Kontonavn`, `IB`, `Netto_HB`, `Beregnet_UB`, `Faktisk_UB` og `Avvik`.
3. **Kontoer i kun én kilde:** Gitt en konto som kun finnes i HB (med netto bevegelse $\neq 0$) eller kun i SB (der $\text{IB} \neq \text{UB}$), skal denne fanges opp som et avvik med eksakt avviksbeløp.
4. **Kontoer uten bevegelse:** Gitt en konto i SB med $\text{IB} = \text{UB}$ og ingen transaksjoner i HB, skal denne godkjennes med avvik `0.00`.
5. **Ytelse:** Kryssavstemming på opptil 5 000 HB-transaksjoner skal fullføres på under 1 sekund.
