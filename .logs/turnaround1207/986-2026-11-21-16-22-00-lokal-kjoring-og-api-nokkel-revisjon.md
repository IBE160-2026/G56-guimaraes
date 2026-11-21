# Lokal kjøring og API-nøkkel-revisjon

## 2026-11-21 kl. 16:22 — turnaround1207

### Oppgave
Revidere repositoriet opp mot kravet om lokal kjøring uten publisering, samt fullstendig dokumentasjon i `README.md` av oppstartssteg og nødvendige API-nøkler/miljøvariabler, og deretter gjennomføre godkjente utbedringer.

### Plan
- Skanne kodebasen for miljøvariabler, API-nøkler, Python-versjon, pakkefiler, startkommandoer og eventuelle hardkodede filstier eller databaseavhengigheter.
- Sammenligne funnene mot `README.md` og `.env.example`, og levere avviksrapport + forslag før filendringer.
- Etter godkjenning: oppdatere `src/app.py` (faktisk innlesing av `.env` / `OPENAI_API_KEY` via `python-dotenv`), `.env.example` og `README.md`.
- Verifisere syntaks, `.env`-innlasting og relevante tester i `pytest`.

### Resultat
- **Kodefiks i `src/app.py`:** Lagt til `load_dotenv(override=False)` fra `python-dotenv` og støtte for at `OPENAI_API_KEY` hentes fra miljøvariabel/`.env` når *Mock KI* er skrudd av og tekstfeltet står tomt (med manuell inntasting som overstyring).
- **Dokumentasjon i `.env.example` og `README.md`:**
  - Lagt til dedikert tabell og steg-for-steg guide under **🔑 API-nøkler og Miljøvariabler** (`OPENAI_API_KEY` for `gpt-4o-mini` på Side 7, samt valgfri `G56_DB_PATH`).
  - Oppdatert **🚀 Hurtigstart** med plattformspesifikke kommandoer for Windows PowerShell (inkl. `ExecutionPolicy`-merknad), Windows CMD og macOS/Linux.
  - Rettet utdaterte opplysninger i `README.md`: oppdatert fra 4 sider / `st.navigation` til 8 sider / `st.sidebar.radio`, og fra 43 til 56 tester (6 testfiler).
- **Verifisering etter siste endring:**
  - `python -m py_compile app.py src/app.py` — OK.
  - `dotenv`-innlastingstest av `OPENAI_API_KEY` — OK.
  - `pytest -v tests/test_compliance.py tests/test_data_pipeline.py tests/test_database.py tests/test_ledger_analytics.py tests/test_reporting.py` — 52 bestått, 1 feilet (`test_ai_firewall_strips_sensitive_company_and_account_info`, eksisterende feil før denne økten).
  - `pytest -v tests/test_app_ui.py -k "not test_ui_renders_fallback_warning"` — 2 bestått, 1 deselected.
  - `test_ui_renders_fallback_warning_and_supports_clear_all_history` (`AppTest`) og direkte Streamlit server-oppstart hang/ble avbrutt i sandkassen.
- Endringene i `src/app.py`, `.env.example` og `README.md` står ukommittert i arbeidskopien.

### Åpne punkter
- `tests/test_reporting.py::TestReportingAndExport::test_ai_firewall_strips_sensitive_company_and_account_info` feiler (eksisterende feil: `Salgs- og Driftsinntekt (NS 4102)` finnes ikke i den serialiserte payloaden fordi `kostnadsdrivere_topp_5` bare inneholder kostnadskontoer).
- Verifisere `streamlit run app.py` (inkl. `.env`-innlasting i sidepanelet) og `test_ui_renders_fallback_warning_and_supports_clear_all_history` lokalt utenfor sandkassen.
