# STORY-2.2: Mapping til NS 4102 og deterministisk nøkkeltallsberegning

## Tittel
Mapping til NS 4102 og deterministisk nøkkeltallsberegning

## Brukerhistorie
* **Som en:** Daglig leder
* **Ønsker jeg:** At kontoene klassifiseres etter Norsk Standard Kontoplan (NS 4102) og at sentrale resultat- og balansenøkkeltall beregnes deterministisk av systemet
* **Slik at:** Nøkkeltallene er 100 % etterprøvbare og fri for KI-hallusinasjoner.

## Beskrivelse
Implementer deterministisk klassifisering av 4-sifrede norske kontonumre etter NS 4102 og en deterministisk nøkkeltallsmotor for MVP-kjerneflyten:
* Klassifiser kontonumre deterministisk etter første siffer:
  * `1xxx`: Eiendeler
  * `2xxx`: Egenkapital og Gjeld
  * `3xxx`: Salgs- og Driftsinntekt
  * `4xxx–7xxx`: Driftskostnader (med `4xxx` som varekostnad, `5xxx` som lønnskostnad, `6xxx–7xxx` som andre driftskostnader)
  * `8xxx`: Finans og Skatt
  * Øvrige: Udefinert
* Beregn følgende kjerne-nøkkeltall deterministisk i Python/Pandas med vern mot null-divisjon:
  * Resultat: `driftsinntekter`, `varekostnad`, `bruttofortjeneste`, `bruttomargin`, `lonnskostnad`, `andre_driftskostnader`, `samlede_driftskostnader`, `driftsresultat` (EBIT), `driftsmargin`, `ordinaert_resultat`
  * Balanse og likviditet: `bankinnskudd`, `kundefordringer`, `leverandorgjeld`, `arbeidskapital`, `likviditetsgrad_1`

**Forventede filer som opprettes eller endres:**
* `src/compliance_engine.py`
* `src/views/upload_and_control.py`
* `tests/test_compliance.py`

## Tekniske restriksjoner
* **The AI Firewall:** Absolutt forbud mot å bruke LLM til å summere, trekke fra eller beregne nøkkeltall og marginer.
* **Null-divisjonsvern:** Alle forholdstall (marginer, likviditetsgrad) skal håndtere nevner lik `0` kontrollert uten `ZeroDivisionError` eller `NaN`/`inf` i utdata.
* **Norsk standard:** Fortegnskonvensjoner i norsk regnskap (inntekter og gjeld/egenkapital som kreditsaldoer i saldobalansen) skal håndteres konsistent og deterministisk.

## Akseptansekriterier (Testbare)
*Kravkobling: FR-2.3, FR-2.4, NFR-1.1, NFR-5.1*

1. **NS 4102-klassifisering:** Gitt kontonumre i intervallene `1000–1999`, `2000–2999`, `3000–3999`, `4000–7999`, `8000–8999` samt ugyldige/ukjente kontonumre (f.eks. `9999` eller `ABC`), skal klassifiseringsfunksjonen returnere eksakt riktig kontoklasse for alle tilfeller.
2. **Referansefasit (`saldobalanse_balansert.csv`):** Gitt det balanserte referansedatasettet i `data/sample/saldobalanse_balansert.csv`, skal nøkkeltallsmotoren beregne eksakt:
   * `driftsinntekter = 200 000,00` NOK
   * `samlede_driftskostnader = 90 000,00` NOK
   * `driftsresultat (EBIT) = 110 000,00` NOK
   * `driftsmargin = 55,0` %
3. **Komplett KPI-sett og null-divisjonsvern:** Gitt en gyldig saldobalanse (også med `0` i driftsinntekter eller `0` i kortsiktig gjeld), skal samtlige 15 kjerne-nøkkeltall returneres som gyldige numeriske verdier uten unntak.
