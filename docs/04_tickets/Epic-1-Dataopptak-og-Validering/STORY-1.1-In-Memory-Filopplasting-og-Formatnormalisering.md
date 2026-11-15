# STORY-1.1: Sikker in-memory filopplasting og norsk formatnormalisering

## Tittel
Sikker in-memory filopplasting (Data i bevegelse) og norsk formatnormalisering

## Brukerhistorie
* **Som en:** Daglig leder
* **Ønsker jeg:** At opplastede Saldobalanse- (SB) og Hovedbok-filer (HB) i CSV- eller Excel-format alltid behandles in-memory (`io.BytesIO`) av sikkerhetshensyn
* **Slik at:** Jeg kan kontrollere norske regnskapsformater uten manuell filkonvertering og uten at rå regnskapsfiler mellomlagres på disk.

## Beskrivelse
Implementer funksjonalitet for sikker innlesing, formatkonvertering og kolonnenormalisering av norske regnskapsfiler (Saldobalanse og Hovedbok) direkte i minnet:
* Autodeteksjon av CSV-skilletegn (`,`, `;`, `\t`) og nordiske tegnsett (UTF-8, ISO-8859-1 / Windows-1252) samt støtte for Excel (`.xlsx`).
* Konvertering av norske tallformater med mellomrom eller punktum som tusenskilletegn og komma som desimaltegn (f.eks. `100 000,00` og `15.000,25`) til numeriske `float`-verdier.
* Normalisering av kjente kolonnevarianter fra norske regnskapssystemer (som `Kontonr`, `Konto ID`, `Debetbeløp`, `Kreditbeløp`, `IB Beløp`, `UB Beløp`) til standardnavnene `Konto`, `Kontonavn`, `Debet`, `Kredit`, `IB` og `UB`.
* Validering av at påkrevde kolonner finnes for henholdsvis Saldobalanse og Hovedbok, med tydelig norsk feilmelding ved tomme eller ufullstendige filer.

**Forventede filer som opprettes eller endres:**
* `src/data_pipeline.py`
* `src/views/upload_and_control.py`
* `tests/test_data_pipeline.py`

## Tekniske restriksjoner
* **The AI Firewall:** Ingen LLM-kall eller ekstern nettverkskommunikasjon i denne storyen; all parsing og validering skal være 100 % deterministisk i Python/Pandas.
* **Data i bevegelse:** Opplastede råfiler skal utelukkende behandles i minnet (`io.BytesIO`) og aldri skrives til disk eller midlertidige filer.
* **Brukergrensesnitt:** Bruk native Streamlit-komponenter (`st.file_uploader`, `st.error`) uten `unsafe_allow_html=True`.
* **Ytelse:** Innlesing og normalisering for datasett opptil 5 000 rader skal skje uten merkbar forsinkelse (del av totalt < 5 sekunder ende-til-ende).

## Akseptansekriterier (Testbare)
*Kravkobling: FR-1.1, FR-1.2, NFR-3.1, NFR-5.1*

1. **In-memory behandling:** Gitt en opplastet CSV- eller `.xlsx`-strøm (`io.BytesIO`), skal innlesingsfunksjonen returnere en validert `pandas.DataFrame` uten å opprette filer på filsystemet.
2. **Skilletegn og tegnsett:** Gitt CSV-filer med skilletegn `;`, `,` eller `\t` og tegnsett UTF-8 eller Latin-1 med norske bokstaver (`ÆØÅæøå`), skal filen parses korrekt med bevarte kontonavn.
3. **Norsk tallformat:** Gitt tekstverdier som `"100 000,00"`, `"15.000,25"` og `"-2 500,50"`, skal parseren konvertere dem nøyaktig til `100000.0`, `15000.25` og `-2500.5`.
4. **Kolonnenormalisering:** Gitt en fil med kolonnevarianter som `Kontonr`, `Debetbeløp`, `Kreditbeløp`, `IB Beløp` og `UB Beløp`, skal systemet mappe dem til standardkolonnene `Konto`, `Debet`, `Kredit`, `IB` og `UB`.
5. **Feilhåndtering ved ugyldig input:** Gitt en tom fil eller en fil som mangler påkrevde kolonner, skal funksjonen avvise inputen og kaste/returnere en forståelig norsk feilmelding som navngir manglende kolonner.
