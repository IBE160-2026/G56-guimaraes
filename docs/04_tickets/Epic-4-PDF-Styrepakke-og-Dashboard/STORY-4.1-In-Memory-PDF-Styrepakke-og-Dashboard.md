# STORY-4.1: Nedlasting av PDF-styrepakke i minnet og MVP-dashboard

## Tittel
Nedlasting av PDF-styrepakke i minnet og MVP-dashboard

## Brukerhistorie
* **Som en:** Daglig leder
* **Ønsker jeg:** Å se kontrollstatus, nøkkeltall og KI-analyse i dashboardet og laste ned en ferdig formatert PDF-rapport med tittel, avstemmingsstatus, ledelsesanalyse, faresignaler og tiltakstabell direkte fra minnet
* **Slik at:** Jeg kan distribuere en utskriftsklar styrepakke uten at sensitive rapportfiler mellomlagres på disk.

## Beskrivelse
Implementer in-memory PDF-generering med ReportLab og koble MVP-dashboardet til hele kjerneflyten:
* Generer en strukturert PDF-styrepakke (`src/pdf_generator.py`) direkte til `io.BytesIO` med tittel, selskaps-/periodeinformasjon, avstemmingsstatus (grønn godkjent / rød avvik), avvikstabell ved feil, deterministisk nøkkeltallstabell, `ManagementCommentary`-ledelsesnotat, faresignaler og prioritert tiltakstabell.
* Sikre full støtte for norske spesialtegn (`ÆØÅæøå`) og formatering av store norske tall (`100 000,00`).
* Tilby valg mellom innebygde eksempeldatasett (Grønn sti: balansert / Rød sti: med avvik fra `data/sample/`) eller egen filopplasting i Streamlit, samt direkte nedlastingsknapp (`st.download_button`) med filnavnet `Styrepakke_Ledelsesrapport.pdf`.

**Forventede filer som opprettes eller endres:**
* `src/pdf_generator.py`
* `src/views/upload_and_control.py`
* `src/views/ai_advisor_and_export.py`
* `tests/test_reporting.py`
* `tests/test_app_ui.py`

## Tekniske restriksjoner
* **The AI Firewall:** PDF-generatoren skal utelukkende formatere og presentere ferdig verifiserte tall og `ManagementCommentary`; ingen nye regnskapsberegninger eller LLM-kall i eksportlaget.
* **Data i bevegelse (`io.BytesIO`):** PDF-en skal genereres 100 % i minnet (`io.BytesIO`) og aldri skrives til midlertidige filer på disk.
* **Brukergrensesnitt & WCAG:** Bruk native Streamlit-komponenter uten `unsafe_allow_html=True`. PDF og UI skal bruke semantiske statusfarger (grønn `#16a34a`, rød `#b91c1c`, mørk blå `#1e3a8a`) med kontrast $\ge 4,5:1$.
* **Ytelse:** PDF-generering og ende-til-ende MVP-flyt i testmodus skal fullføres på under 5 sekunder.

## Akseptansekriterier (Testbare)
*Kravkobling: FR-4.1, FR-4.2, NFR-2.1, NFR-3.1, NFR-4.1*

1. **Gyldig in-memory PDF:** Gitt verifiserte nøkkeltall, avstemmingsresultat og et `ManagementCommentary`-objekt, skal PDF-generatoren returnere en gyldig PDF-strøm (`io.BytesIO` som starter med `%PDF-`) uten å opprette filer på disk.
2. **Norske spesialtegn og store tall:** Gitt tekst og kontonavn med `ÆØÅæøå` samt beløp over `1 000 000,00`, skal PDF-en genereres uten tegnsettfeil eller layoutkrasj.
3. **Avviksstatus i PDF:** Gitt både grønn sti (0 avvik) og rød sti (med kontoavvik), skal PDF-en gjenspeile riktig status og inkludere avvikstabellen når avvik foreligger.
4. **UI-nedlasting og ende-til-ende-flyt:** I Streamlit `AppTest` skal brukeren kunne velge eksempeldatasett (Grønn/Rød sti), se kontrollstatus og KI-notat, og ha aktiv nedlastingsknapp for `Styrepakke_Ledelsesrapport.pdf` med total kjøretid $< 5$ sekunder.
