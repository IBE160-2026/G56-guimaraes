# STORY-1.2: Dobbelt bokføringskontroll

## Tittel
Dobbelt bokføringskontroll ($\sum \text{Debet} = \sum \text{Kredit}$)

## Brukerhistorie
* **Som en:** Regnskapsfører eller daglig leder
* **Ønsker jeg:** At systemet umiddelbart stopper prosesseringen dersom $\sum \text{Debet} \neq \sum \text{Kredit}$ i Saldobalansen eller Hovedboken
* **Slik at:** Jeg aldri rapporterer på et matematisk ubalansert regnskap.

## Beskrivelse
Implementer deterministisk balansekontroll som kontrollerer grunnprinsippet om dobbelt bokføring i både Saldobalanse (SB) og Hovedbok (HB) før videre avstemming, nøkkeltallsberegning, KI-analyse eller rapporteksport tillates:
* Beregne $\sum \text{Debet}$ og $\sum \text{Kredit}$ samt absolutt differanse i både SB og HB.
* Godkjenne balansen dersom $|\sum \text{Debet} - \sum \text{Kredit}| \le 0,01$ NOK (flyttallstoleranse).
* Avvise regnskapet med tydelig norsk feilmelding og eksakt differansebeløp (med to desimaler) dersom avviket overstiger `0,01` NOK.
* Blokkere videre steg i brukergrensesnittet når ubalanse oppdages.

**Forventede filer som opprettes eller endres:**
* `src/compliance_engine.py`
* `src/views/upload_and_control.py`
* `tests/test_compliance.py`

## Tekniske restriksjoner
* **The AI Firewall:** Ingen LLM-kall tillatt; all summering og avvikskontroll skal utføres deterministisk i Python/Pandas.
* **Avrundingstoleranse:** Toleransegrensen skal være eksakt `0.01` NOK.
* **WCAG & UI:** Status- og feilmeldinger i UI skal benytte semantiske statusfarger (grønn `#16a34a` ved godkjent, rød `#b91c1c` ved ubalanse) kombinert med tydelig tekstlig etikett i native Streamlit-komponenter.

## Akseptansekriterier (Testbare)
*Kravkobling: FR-1.3, NFR-2.1, NFR-4.1*

1. **Balansert regnskap:** Gitt en Saldobalanse og Hovedbok der $|\sum \text{Debet} - \sum \text{Kredit}| \le 0,01$ NOK (inkludert referansedatasettet i `data/sample/`), skal balansekontrollen returnere godkjent status (`True`) med differanse $\le 0,01$.
2. **Ubalansert regnskap:** Gitt en Saldobalanse eller Hovedbok der $|\sum \text{Debet} - \sum \text{Kredit}| > 0,01$ NOK (f.eks. 150,25 NOK i ubalanse), skal funksjonen returnere avvist status (`False`) og rapportere nøyaktig differansebeløp med to desimaler (`150,25`).
3. **Blokkering av videre flyt:** Når balansekontrollen feiler i UI-flyten, skal systemet vise rød feilmelding og blokkere videre nøkkeltallsberegning, KI-analyse og PDF-eksport.
4. **Ytelse:** Balansekontroll på datasett opptil 5 000 rader skal fullføres på under 1 sekund.
