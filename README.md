# G56 — Ledelsesrapport og forenklet kontroll av regnskap med KI

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

**Prosjektmedlem:**
* Victor Guimaraes (Gruppe G56)

---

## 🎓 Hvordan prosjektet oppfyller IBE160-læringsmålene

Dette prosjektet er utviklet for å demonstrere samtlige kjernekompetanser i **IBE160 Programmering med KI**:

1. **Aktiv styring av KI (Ikke passiv bruk):**
   * Utviklingen er utført utelukkende med **Google Gemini Antigravity** som agentisk parprogrammerer.
   * Studenten har definert arkitektoniske rekkverk (*The AI Firewall*), avvist overoptimistiske forslag (f.eks. OCR-tolkning og Altinn-scraping) og styrt utviklingen gjennom seks dokumenterte iterasjoner.
2. **Klar arbeidsdeling: "Koden regner, KI forklarer":**
   * Ingen språkmodell utfører summeringer eller regnskapskontroll.
   * Dobbelt bokføring ($\sum D = \sum K$), kryssavstemming ($IB + \Delta HB = UB$), CFO-nøkkeltall og lønnsomhetspotensial i NOK skjer 100 % deterministisk i Python/Pandas/SQLite. Runtime-LLM (`gpt-4o-mini`) mottar utelukkende ferdig aggregerte nøkkeltall og valideres via Pydantic.
3. **Kvalitetssikring og feilretting av KI-generert kode:**
   * **56 automatiserte enhetstester (`pytest`)** dekker balansekontroll, kryssavstemming, CFO-nøkkeltall, HB-drilldown, SQLite-historikk, filformater, flersides UI samt PDF- og HTML-generering.
   * Seks konkrete bugs i kode og dataflyt (flyttallsunøyaktighet, død kode, særnorske skilletegn, rapportkonsistens, fortegnsfeil i klasse 2 og duplikatkolonner i HB) ble identifisert og rettet (dokumentert i `docs/KVALITETSSIKRING_OG_TESTING.md`).
4. **Frakoblet sensormodus:**
   * Applikasjonen kjører 100 % lokalt og offline via syntetiske eksempeldatasett med fasit og innebygd SQLite (`sqlite3`), uten behov for eksterne API-nøkler eller databaseservere.

---

## 📌 Om Prosjektet (v2.0 — Strategisk Finansanalyse & Regnskapskontroll)

Dette prosjektet leverer en flersides webapplikasjon bygget i **Python**, **Streamlit (`st.sidebar.radio`)** og **SQLite** som løser sentrale behov for små og mellomstore bedrifter (SMB) uten egen økonomisjef:

1. **Opplasting & Automatisk Internkontroll (Side 1):** 
   * Dobbelt bokføringskontroll: Verifiserer at $\sum \text{Debet} = \sum \text{Kredit}$ i både **Saldobalanse (SB)** og **Hovedbok (HB)**.
   * Kryssavstemming av bevegelse: Verifiserer at formelen $\text{Inngående Balanse (IB)} + \sum(\text{Transaksjoner i HB}) = \text{Utgående Balanse (UB i SB)}$ stemmer per konto. Eventuelle avvik flagges med kontonummer, kontonavn og differanse.
2. **Revisors avstemming (Side 2):**
   * Detaljert revisorvisning med MVA- og NS 4102-kontroller samt avviksrapportering per konto.
3. **Finansiell Analyse & Hovedbok-Drilldown (Side 3):**
   * Automatisk mapping mot **Norsk Standard Kontoplan (NS 4102)**.
   * Deterministisk beregning av **Lønnsomhet** (driftsinntekter, bruttomargin, lønnsandel, EBIT, driftsmargin), **Likviditet** (arbeidskapital, likviditetsgrad 1 og 2), **Soliditet** (egenkapitalandel, gjeldsgrad) og **Rentabilitet** (TKR og EKR).
   * Interaktiv **Hovedbok-utforsker** med løpende saldo fra IB til UB og **bilagsinspektør** som sjekker debet/kredit på enkeltbilag.
4. **Fremtidsrettede v2.0-moduler (Side 4–6):**
   * Visuelle/deterministiske konsepter for *Operasjonell analyse* (Side 4), *Bransjesammenligning (NACE)* (Side 5) og *Forhandling og anbud (RFQ)* (Side 6).
5. **Deterministisk Lønnsomhetsmotor, KI-Rådgiver og Eksport (Side 7):**
   * Regelbasert Python-motor som beregner eksakt NOK-potensial opp mot SMB-normer før tallene sendes over **The AI Firewall** til `gpt-4o-mini` (via Pydantic `ManagementCommentary`).
   * Genererer en presentasjonsklar styrepakke eller operativ beslutningsrapport direkte i minnet (`io.BytesIO`) både som **PDF** (ReportLab) og som en selvstendig, offline-klar **HTML5-fil**.
6. **Relasjonell SQLite-Database og Historikksammenligning (Side 8):**
   * Automatisk lagring i en lokal, git-ignorert SQLite-database (`data/g56_accounting.db`) med normaliserte tabeller, fremmednøkler (`ON DELETE CASCADE`), SQLite Window Functions og SHA-256-deduplikasjon.

```text
+------------------------------------------------------------------------------------+
|  🧭 Sidepanel: [1. Kontroll] [2. Revisor] [3. Analyse & HB] [4-6. v2.] [7. KI] [8. Historikk]
|  [ Driftsinntekter: 200 000 NOK ] [ EBIT: 110 000 NOK ] [ EK-andel: 81.5 % ]       |
|  🏆 Hovedkonklusjon: Selskapet leverer 55.0 % driftsmargin med full avstemming.    |
|  [ 📊 Lønnsomhet ] [ 💧 Likviditet ] [ 🏛️ Soliditet & TKR/EKR ] [ 🛡️ Revisor ]      |
|  [ 📥 Last ned Styrepakke (PDF) ]        [ 📥 Last ned Styrepakke (HTML) ]         |
+------------------------------------------------------------------------------------+
```

---

## 🚀 Hurtigstart — Kjør applikasjonen lokalt

Applikasjonen kjører 100 % lokalt på din maskin uten eksterne databaseservere, Docker eller skytjenester. Lokal historikk lagres automatisk i SQLite (`data/g56_accounting.db`, opprettes ved første oppstart).

### Systemkrav
* **Python:** Versjon **3.11** (anbefalt, verifisert i CI) eller 3.10.
* **Internett:** Kun nødvendig ved installasjon av pakker (`pip`) og ved valgfrie live-kall mot OpenAI API. **Appen fungerer 100 % frakoblet i testmodus (Mock KI).**

### 1. Klon repositoriet og naviger til mappen
```bash
git clone https://github.com/IBE160-2026/G56-guimaraes.git
cd G56-guimaraes
```

### 2. Opprett virtuelt miljø og installer avhengigheter

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
# Merk: Hvis PowerShell blokkerer skript (ExecutionPolicy), kjør først:
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
pip install --upgrade pip
pip install -r requirements.txt
```
*(Alternativt i Windows CMD: `.\.venv\Scripts\activate.bat`)*

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Start applikasjonen
Kjør følgende kommando fra rotmappen (`G56-guimaraes/`):
```bash
streamlit run app.py
```
*(Alternativt på Windows: kjør `.\scripts\start.ps1` eller `scripts\start.bat`. `app.py` i rotmappen legger automatisk `src/` til søkestien og starter `src/app.py`.)*

Applikasjonen åpner seg automatisk i nettleseren på `http://localhost:8501`.

---

## 🔑 API-nøkler og Miljøvariabler

Applikasjonen kan kjøres **helt uten API-nøkler** i standardmodus (**Mock KI**). Dersom du ønsker å teste generering av ledelsesrapport med ekte språkmodell, trengs følgende:

| Variabel / Felt | Påkrevd? | Tjeneste / Modell | Hva den brukes til |
|---|---|---|---|
| `OPENAI_API_KEY` | **Valgfri** *(ikke nødvendig i Mock KI)* | OpenAI API (`gpt-4o-mini`) | Brukes kun i Steg B på **Side 7 (`💡 7. KI-Rådgiver & Eksport`)** til å formulere `ManagementCommentary` ut fra anonymiserte nøkkeltall over *The AI Firewall*. |
| `G56_DB_PATH` | **Valgfri** *(kun for avansert bruk / testing)* | Lokal SQLite | Overstyrer standard databasefilsti (`data/g56_accounting.db`). |

### Slik legger du inn OpenAI API-nøkkel
1. Skaff en API-nøkkel fra OpenAI Platform (`https://platform.openai.com/api-keys`).
2. **Enten via `.env`-fil (anbefalt):**
   Kopier malen `.env.example` til `.env` i rotmappen (`.env` er ekskludert i `.gitignore`):
   ```bash
   # PowerShell / macOS / Linux
   cp .env.example .env
   ```
   *(Windows CMD: `copy .env.example .env`)*
   Lim inn nøkkelen i `.env`:
   ```env
   OPENAI_API_KEY=sk-din-openai-api-nokkel-her
   ```
   Fjern deretter avkrysningen for **«Bruk testmodus (Mock KI)»** i sidepanelet — applikasjonen leser automatisk `OPENAI_API_KEY` fra `.env` / miljøvariabel når tekstfeltet står tomt.
3. **Eller direkte i grensesnittet:**
   Fjern avkrysningen for **«Bruk testmodus (Mock KI)»** i sidepanelet til venstre og lim inn nøkkelen direkte i feltet **`OpenAI API-nøkkel:`**.

---

## 🧪 Testing og Sensor-Visning (Ingen API-nøkkel påkrevd)

I sidepanelet til venstre i applikasjonen kan du teste hele systemet uten å laste opp egne filer eller oppgi API-nøkkel:

1. **«Bruk eksempeldata (Balansert - Grønn sti)»:**
   * Laster automatisk inn `data/sample/saldobalanse_balansert.csv` og `data/sample/hovedbok_balansert.csv`.
   * Viser grønn balansekontroll og full avstemmingskonsistens (0 avvik) på Side 1 og 2.
   * Gå til **Side 7 (`💡 7. KI-Rådgiver & Eksport`)** og klikk **«🚀 Generer Strategisk Ledelsesrapport (KI)»** for å se CFO-analysen og laste ned PDF-/HTML-rapport.
2. **«Bruk eksempeldata (Med avvik - Rød sti)»:**
   * Laster inn `data/sample/hovedbok_med_avvik.csv`.
   * Viser hvordan systemet umiddelbart oppdager konstruerte avvik på konto 1500 (-30 000 NOK) og 1920 (+30 000 NOK) i en rød varslingstabell.
   * Se hvordan KI-en automatisk tilpasser analysen på Side 7 og utsteder en formell revisjonsadvarsel til styret.
3. **Frakoblet Sensormodus («Bruk testmodus (Mock KI)»):**
   * Avkrysset som standard. Bypasser OpenAI API og returnerer en deterministisk, Pydantic-validert rapport offline.

### Kjøre automatiserte tester (`pytest`)
For å kjøre samtlige **56 automatiserte enhetstester** som verifiserer regnskapslogikken, CFO-nøkkeltall, Hovedbok-drilldown, SQLite-historikk, feilhåndtering, flersides UI samt PDF- og HTML-generering:
```bash
pytest -v tests/
```
*(Alternativt på Windows: kjør `.\scripts\run_tests.ps1` eller dobbeltklikk på `scripts/run_tests.bat`.)*

---

## 📚 Prosessdokumentasjon (BMAD og Sensorveiledning)

For å sikre full sporbarhet fra idé og krav til ferdig kode og kvalitetssikring (kriterium 1–5 i sensorveiledningen), er dokumentasjonen strukturert etter BMAD-metodikken:

* 🏛️ **[docs/00_course_and_brief/sensorveiledning.md](./docs/00_course_and_brief/sensorveiledning.md)**: *(Offisiell sensorveiledning for emnet IBE160)*
  * Eksamensveiledningens 7 vurderingskriterier, vekting og A–F kjennetegn.
* 🏛️ **[docs/00_course_and_brief/tilbakemelding-product-brief.md](./docs/00_course_and_brief/tilbakemelding-product-brief.md)**: *(Faglærers evaluering av opprinnelig brief)*
  * Tilbakemeldingen som la grunnlaget for scoping og spisset kjerneflyt (SB + HB).
* 📋 **[docs/00_course_and_brief/brief-ki-logg.md](./docs/00_course_and_brief/brief-ki-logg.md)**: *(KI-logg fra brief-fasen)*
  * Dokumenterer systematisk styring, prompting og korrigering av KI under utarbeidelsen av Product Brief.
* 📄 **[docs/KI_STYRING_OG_PROMPTS.md](./docs/KI_STYRING_OG_PROMPTS.md)**: *(Sensorveiledning Kriterium 1 - 30 %)*
  * Dokumentasjon av hvordan gruppen har styrt, korrigert og forbedret KI gjennom seks iterasjoner.
  * Fullstendig oversikt over system- og brukerprompts, hyperparametre og governance-regler.
* 📄 **[docs/01_analysis/AVVIK_FRA_PROPOSAL.md](./docs/01_analysis/AVVIK_FRA_PROPOSAL.md)**: *(Sensorveiledning Kriterium 2 - 20 %)*
  * Begrunnelse for omfangsjustering fra opprinnelig proposal til v1 etter faglærers tilbakemelding.
* 📄 **[docs/KVALITETSSIKRING_OG_TESTING.md](./docs/KVALITETSSIKRING_OG_TESTING.md)**: *(Sensorveiledning Kriterium 3 - 15 %)*
  * Dokumentasjon av enhetstestene i pytest (utvidet til 56 tester i kodebasen).
  * Seks konkrete eksempler på feil avdekket i kode/dataflyt og hvordan de ble rettet (Code Review).
* 📄 **[docs/03_ux/UX_DESIGN_OG_WIREFRAMES.md](./docs/03_ux/UX_DESIGN_OG_WIREFRAMES.md)**: *(Sensorveiledning Kriterium 4 - 10 %)*
  * Brukerreise for daglig leder, 4-siders `st.navigation`-arkitektur, ASCII-wireframes og universell utforming (WCAG).
* 📄 **[docs/04_architecture/ARCHITECTURE.md](./docs/04_architecture/ARCHITECTURE.md)**: *(Sensorveiledning Kriterium 5 - 10 %)*
  * Teknisk systemdesign, dataflyt, "The AI Firewall", relasjonelt SQLite ER-skjema og mock-arkitektur.
* 📄 **[docs/02_product/PRD.md](./docs/02_product/PRD.md)**:
  * Product Requirements Document (v2.0) med 8 Epics, funksjonelle krav og komplett sporbarhetsmatrise.
* 📄 **[data/sample/README.md](./data/sample/README.md)**:
  * Dokumentasjon av testdatasett og matematisk fasit (både balanserte filer og filer med konstruerte feil).

---

## 📂 Mappestruktur

```text
G56-guimaraes/
├── .agents/skills/                     # Gemini Antigravity Skills (BMAD roller & sesjonslogg)
├── .github/workflows/ci.yml           # GitHub Actions automatisert testkjøring (CI)
├── .githooks/pre-push                  # Lokal git hook for forhåndstesting før push
├── .logs/turnaround1207/               # Sesjonslogger og åpne punkter (issues.md)
├── .streamlit/config.toml              # Tema- og serverkonfigurasjon for Streamlit
├── _bmad/                              # BMAD rammeverkmoduler (_config, bmm, cis, core, custom)
├── scripts/                            # Hjelpeskript for oppstart og testkjøring
├── app.py                              # Hovedinngangspunkt for Streamlit (rot)
├── AGENTS.md                           # Felles agentinstruksjoner (Norsk språk, BMAD-regler)
├── GEMINI.md                           # Gemini Antigravity prosjektregler ("The AI Firewall")
├── .gitattributes                      # Konsistente linjeskift (LF) på tvers av OS
├── requirements.txt                    # Nødvendige Python-avhengigheter
├── .env.example                        # Mal for API-nøkler (ingen hemmeligheter)
├── .gitignore                          # Ekskluderer venv, cache, *.db og hemmeligheter
├── README.md                           # Denne veiledningen
├── product-brief.md                    # Revidert Product Brief (Kjerneversjon: SB + HB)
├── prosjektplan.md                     # Fremdriftsplan for semesteret
├── src/                                # Kildekode
│   ├── app.py                          # Flersides Streamlit-orkestrator (st.sidebar.radio)
│   ├── app_logging.py                  # Strukturert in-memory/stdout logging
│   ├── compliance_engine.py            # Balansekontroll, kryssavstemming, NS 4102 og CFO KPI-er
│   ├── data_pipeline.py                # Skuddsikker fillasting (komma, semikolon, desimaler)
│   ├── database.py                     # Relasjonell SQLite-motor (6 tabeller, SHA-256, Window Func)
│   ├── ledger_analytics.py             # HB konto-drilldown, bilagsinspektør og lønnsomhetsmotor
│   ├── llm_integration.py              # OpenAI Pydantic Structured Outputs og mock-modus
│   ├── pdf_generator.py                # In-memory ReportLab PDF-motor
│   ├── html_report.py                  # In-memory selvstendig HTML5-styrepakke
│   └── views/                          # Flersides visningsmoduler (8 sider)
│       ├── upload_and_control.py       # Side 1: Filinntak, balanse- og kryssavstemming
│       ├── auditor_reconciliation.py   # Side 2: Revisors avstemming, MVA og NS 4102
│       ├── financial_analysis.py       # Side 3: CFO nøkkeltall, HB-utforsker og bilagsinspektør
│       ├── operational_analysis.py     # Side 4: Operasjonell analyse (v2.0)
│       ├── industry_benchmarking.py    # Side 5: Bransjesammenligning NACE (v2.0)
│       ├── negotiation_and_bidding.py  # Side 6: Forhandling og anbud / RFQ (v2.0)
│       ├── ai_advisor_and_export.py    # Side 7: Lønnsomhetsmotor, KI-rapport og PDF/HTML-eksport
│       └── history_and_trends.py       # Side 8: SQLite-historikk, trendgrafer og gjenåpning
├── tests/                              # Automatiserte tester (pytest — 56 tester)
│   ├── test_compliance.py             # Tester for balanse, avstemming, NS 4102 og CFO KPI-er
│   ├── test_data_pipeline.py           # Tester for semikolon, desimalkomma og kolonnenormalisering
│   ├── test_database.py                # Tester for SQLite-persistens, SHA-256 og Window Functions
│   ├── test_ledger_analytics.py        # Tester for HB-drilldown, bilag og lønnsomhetsråd
│   ├── test_reporting.py               # Tester for KI-sammendrag, AI Firewall, PDF- og HTML-eksport
│   └── test_app_ui.py                  # Tester for flersides arkitektur og ende-til-ende flyt
├── data/
│   └── sample/                         # Syntetiske testdatasett med kjent fasit
│       ├── saldobalanse_balansert.csv  # Grønn test: 100 % balanse
│       ├── hovedbok_balansert.csv      # Grønn test: matcher SB perfekt
│       ├── saldobalanse_norsk_semikolon.csv # Norsk eksportformat med semikolon og desimalkomma
│       ├── saldobalanse_med_ubalanse.csv   # Rød test: ubalanse på 10 000 NOK
│       ├── hovedbok_med_avvik.csv      # Rød test: avstemmingsavvik på 30 000 NOK
│       └── README.md                   # Dokumentasjon av testdata og fasit
└── docs/                               # Samlet BMAD- og prosjektdokumentasjon
    ├── KI_STYRING_OG_PROMPTS.md        # Kriterium 1: Prompts, KI-styring og iterasjoner
    ├── KVALITETSSIKRING_OG_TESTING.md  # Kriterium 3: Teststrategi og feilrettingslogg
    ├── 00_course_and_brief/            # Sensorveiledning, tilbakemelding på brief og brief-logg
    ├── 01_analysis/                    # Kriterium 2: Domeneanalyse og avvik fra proposal
    ├── 02_product/                     # PRD (v2.0), Epics og sporbarhetsmatrise
    ├── 03_ux/                          # Kriterium 4: Wireframes og flersides UX-design
    └── 04_architecture/                # Kriterium 5: Teknisk arkitektur og SQLite ER-skjema
```
