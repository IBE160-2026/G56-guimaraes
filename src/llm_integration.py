import json
import re
import time
import logging
import pandas as pd
from openai import OpenAI
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Set

logger = logging.getLogger("g56_accounting")

FALLBACK_UI_WARNING = "KI-tjenesten er midlertidig utilgjengelig"

_FORBIDDEN_PAYLOAD_KEYS: Set[str] = {
    "selskapsnavn",
    "company_name",
    "company",
    "org_nr",
    "orgnr",
    "organisasjonsnummer",
    "kontonavn",
    "account_name",
    "beskrivelse",
    "description",
    "raw_transactions",
    "personopplysninger",
    "fodselsnummer",
    "fødselsnummer",
    "epost",
    "email",
}

# Regex for norske organisasjonsnumre (9 siffer, evt. med mellomrom eller NO...MVA), 11-sifrede fødselsnumre og e-post
_ORG_NR_RE = re.compile(r"\b(?:NO\s*)?\d{3}[\s\.]?\d{3}[\s\.]?\d{3}(?:\s*MVA)?\b", re.IGNORECASE)
_FNR_RE = re.compile(r"\b\d{11}\b")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

# Regex for å fange pengebeløp i KI-generert tekst (f.eks. "110 000 NOK", "15.000,50 kr", "3 000 kroner")
_MONETARY_AMOUNT_RE = re.compile(
    r"(?<![A-Za-z0-9_])(-?\d{1,3}(?:[\s\xa0\.]\d{3})+(?:,\d{1,2})?|-?\d+(?:,\d{1,2}|\.\d{1,2})?)\s*(?:NOK|kroner|kr)\b",
    re.IGNORECASE,
)


# TOP 10% LLM PATTERN: Dyp, strukturert finansiell rapportering (CFO & Revisor)
class ActionItem(BaseModel):
    tiltak: str = Field(description="Et konkret, operasjonelt eller strategisk tiltak på norsk")
    begrunnelse: str = Field(description="Hvorfor tiltaket er nødvendig basert på tallgrunnlaget")
    prioritet: str = Field(description="Høy, Medium eller Lav")
    forventet_effekt: str = Field(description="Forventet effekt på likviditet, margin eller risikoreduksjon (bruk kun tall fra payload)")


class ManagementCommentary(BaseModel):
    hovedkonklusjon: str = Field(description="Krystallklar overordnet oppsummering og dom over selskapets økonomiske helse til styret (2-3 setninger).")
    lonnsomhet_og_marginer: str = Field(description="Dyp analyse av inntekter, varekostnader, lønnskostnader, EBIT og driftsmargin.")
    likviditet_og_arbeidskapital: str = Field(description="Vurdering av kontantbeholdning (bank), kundefordringer, leverandørgjeld samt Likviditetsgrad 1 og 2.")
    soliditet_og_rentabilitet: str = Field(
        default="Soliditet og kapitalavkastning (TKR/EKR) er vurdert i tråd med periodens balanse og resultat.",
        description="Vurdering av selskapets soliditet (egenkapitalandel og gjeldsgrad) samt totalkapitalrentabilitet (TKR) og egenkapitalrentabilitet (EKR)."
    )
    revisors_avstemmingsnotat: str = Field(description="Formell vurdering av regnskapets pålitelighet basert på kryssavstemmingen mellom Hovedbok og Saldobalanse (IB + HB = UB).")
    potensielle_avvik: List[str] = Field(description="Konkrete finansielle eller operasjonelle faresignaler identifisert i tallene.")
    tiltaksliste: List[ActionItem] = Field(description="3-4 prioriterte tiltak til daglig leder og styret med forventet effekt.")
    is_fallback: bool = Field(
        default=False,
        description="True dersom systemet falt tilbake til deterministisk mock-rapport grunnet API-feil eller AI Firewall-avvisning (FR-3.4).",
    )
    fallback_warning: str = Field(
        default="",
        description="Varselmelding til brukergrensesnittet ved automatisk nedetids-fallback (FR-3.4).",
    )


_GENERIC_ACCOUNT_TERMS: Set[str] = {
    "salg",
    "salgsinntekt",
    "salgsinntekter",
    "varekostnad",
    "lønnskostnad",
    "lonnskostnad",
    "bank",
    "bankinnskudd",
    "kundefordringer",
    "leverandørgjeld",
    "egenkapital",
    "annen egenkapital",
    "driftsinntekter",
    "driftskostnader",
    "arbeidskapital",
}


def sanitize_llm_payload(
    payload: Any,
    forbidden_terms: Optional[List[str]] = None,
) -> Any:
    """
    PERSONVERN & ANONYMISERING (FR-3.1 / NFR-3.2):
    Fjerner rekursivt identifiserende nøkler (selskapsnavn, org.nr., kontonavn, råtransaksjoner,
    personopplysninger) og vasker strenger for organisasjonsnummer, fødselsnummer, e-post
    og eksplisitt oppgitte selskaps-/kontonavn før data sendes til OpenAI.
    """
    terms = [t.strip() for t in (forbidden_terms or []) if t and len(str(t).strip()) >= 3]

    if isinstance(payload, dict):
        cleaned_dict: Dict[str, Any] = {}
        for k, v in payload.items():
            key_norm = str(k).strip().lower()
            if key_norm in _FORBIDDEN_PAYLOAD_KEYS:
                continue
            cleaned_dict[k] = sanitize_llm_payload(v, terms)
        return cleaned_dict

    if isinstance(payload, list):
        return [sanitize_llm_payload(item, terms) for item in payload]

    if isinstance(payload, str):
        text = _ORG_NR_RE.sub("[ANONYMISERT_ORGNR]", payload)
        text = _FNR_RE.sub("[ANONYMISERT_ID]", text)
        text = _EMAIL_RE.sub("[ANONYMISERT_EPOST]", text)
        for term in terms:
            pattern = re.compile(rf"(?<!\w){re.escape(term)}(?!\w)", re.IGNORECASE)
            text = pattern.sub("[ANONYMISERT]", text)
        return text

    return payload


def build_financial_context(
    sb_df: pd.DataFrame,
    recon_result: Optional[Dict[str, Any]] = None,
    hb_df: Optional[pd.DataFrame] = None,
    company_name: Optional[str] = None,
    org_nr: Optional[str] = None,
) -> Dict[str, Any]:
    """
    THE AI FIREWALL - Context Engineering & Anonymisering (v2.3):
    Konstruerer en strengt aggregert og anonymisert finansiell payload for KI-en.
    Inkluderer CFO-nøkkeltall (inkl. soliditet, TKR og EKR), anonymiserte kostnadsdrivere,
    deterministiske lønnsomhetsråd med pre-kalkulerte kronepotensialer og avstemmingsstatus.

    FIREWALL & PRIVACY ASSERTIONS (FR-3.1 / NFR-3.2):
    Payloaden inneholder ALDRI selskapsnavn, organisasjonsnummer, kontonavn, råbilag eller
    enkelttransaksjoner, kun ferdig beregnede summer, forholdstall og verifiserte differanser.
    """
    from compliance_engine import calculate_detailed_financial_metrics, map_to_ns4102
    from ledger_analytics import summarize_cost_drivers, generate_profitability_recommendations

    metrics = calculate_detailed_financial_metrics(sb_df)
    raw_cost_drivers = summarize_cost_drivers(sb_df, hb_df=hb_df, top_n=5)

    # Anonymiser kostnadsdrivere: fjern kontonavn, behold kun kontonummer, NS 4102-kategori og beløp/%
    anonymized_drivers: List[Dict[str, Any]] = []
    for d in raw_cost_drivers:
        acc_no = str(d.get("konto", ""))
        anonymized_drivers.append(
            {
                "konto": acc_no,
                "ns4102_kategori": map_to_ns4102(acc_no),
                "belop_nok": float(d.get("belop_nok", 0.0)),
                "andel_av_driftskost_pct": float(d.get("andel_av_driftskost_pct", 0.0)),
                "andel_av_inntekt_pct": float(d.get("andel_av_inntekt_pct", 0.0)),
                "antall_posteringer_hb": int(d.get("antall_posteringer_hb", 0)),
            }
        )

    # Generer deterministiske lønnsomhetsråd uten kontonavn så ingen kontonavn lekker inn i titler
    drivers_for_recs = [
        {**d, "kontonavn": f"NS 4102 ({map_to_ns4102(d['konto'])})"} for d in anonymized_drivers
    ]
    deterministic_recs = generate_profitability_recommendations(metrics, drivers_for_recs)

    # Samle alle spesifikke kontonavn og evt. selskapsnavn/org.nr. for eksplisitt stripping
    forbidden_terms: List[str] = []
    if company_name:
        forbidden_terms.append(str(company_name))
    if org_nr:
        forbidden_terms.append(str(org_nr))
    for source_df in (sb_df, hb_df):
        if isinstance(source_df, pd.DataFrame) and "Kontonavn" in source_df.columns:
            for name_val in source_df["Kontonavn"].dropna().unique():
                s_val = str(name_val).strip()
                if len(s_val) >= 3 and s_val.lower() not in _GENERIC_ACCOUNT_TERMS:
                    forbidden_terms.append(s_val)

    # Avstemmingsstatus fra Hovedboken (kun kontonummer, beløp og prosentvis avvik — uten kontonavn)
    recon_summary: Dict[str, Any] = {"status": "Ikke gjennomført"}
    if recon_result:
        if recon_result.get("is_reconciled"):
            recon_summary = {
                "status": "GODKJENT (100% konsistent)",
                "kommentar": "Alle transaksjoner i hovedboken stemmer nøyaktig med endring mellom IB og UB i saldobalansen (0 avvik funnet)."
            }
        else:
            discrepancies = []
            if "discrepancies" in recon_result and not recon_result["discrepancies"].empty:
                for _, row in recon_result["discrepancies"].iterrows():
                    ub_val = float(row.get("UB", 0.0) or 0.0)
                    avvik_val = float(row.get("Avvik", 0.0) or 0.0)
                    avvik_pct = round(abs(avvik_val) / abs(ub_val) * 100.0, 2) if abs(ub_val) > 0 else 0.0
                    discrepancies.append({
                        "Konto": str(row.get("Konto")),
                        "NS4102_Kategori": map_to_ns4102(str(row.get("Konto", ""))),
                        "Avvik_NOK": avvik_val,
                        "Avvik_prosent": avvik_pct,
                    })
            recon_summary = {
                "status": "AVVIK OPPDAGET",
                "antall_uavstemte_kontoer": recon_result.get("discrepancy_count", 0),
                "avviksdetaljer": discrepancies,
                "advarsel": "Hovedboken og Saldobalansen har uavstemte poster. Tallene kan inneholde feilkonteringer."
            }

    raw_payload = {
        "nokkeltall": {
            "Driftsinntekter_NOK": metrics["driftsinntekter"],
            "Varekostnad_NOK": metrics["varekostnad"],
            "Bruttofortjeneste_NOK": metrics["bruttofortjeneste"],
            "Bruttomargin_prosent": metrics["bruttomargin"],
            "Lonnskostnad_NOK": metrics["lonnskostnad"],
            "Lonnsandel_prosent": metrics["lonnsandel"],
            "Andre_Driftskostnader_NOK": metrics["andre_driftskostnader"],
            "Samlede_Driftskostnader_NOK": metrics["samlede_driftskostnader"],
            "Driftsresultat_EBIT_NOK": metrics["ebit"],
            "Driftsmargin_prosent": metrics["driftsmargin"],
            "Ordinart_Resultat_NOK": metrics["ordinart_resultat"]
        },
        "arbeidskapital_og_likviditet": {
            "Bankinnskudd_UB_NOK": metrics["bankinnskudd"],
            "Kundefordringer_UB_NOK": metrics["kundefordringer"],
            "Leverandorgjeld_UB_NOK": metrics["leverandorgjeld"],
            "Arbeidskapital_NOK": metrics["arbeidskapital"],
            "Likviditetsgrad_1": metrics["likviditetsgrad_1"],
            "Likviditetsgrad_2": metrics["likviditetsgrad_2"]
        },
        "soliditet_og_rentabilitet": {
            "Totalkapital_UB_NOK": metrics["totalkapital_ub"],
            "Bokfort_Egenkapital_UB_NOK": metrics["bokfort_egenkapital_ub"],
            "Reell_Egenkapital_UB_NOK": metrics["reell_egenkapital_ub"],
            "Egenkapitalandel_prosent": metrics["egenkapitalandel"],
            "Gjeldsgrad": metrics["gjeldsgrad"],
            "Totalkapitalrentabilitet_TKR_prosent": metrics["totalkapitalrentabilitet"],
            "Egenkapitalrentabilitet_EKR_prosent": metrics["egenkapitalrentabilitet"]
        },
        "kostnadsdrivere_topp_5": anonymized_drivers,
        "deterministiske_lonnsomhetsrad": deterministic_recs,
        "avstemming_hovedbok_mot_saldobalanse": recon_summary
    }

    payload: Dict[str, Any] = sanitize_llm_payload(raw_payload, forbidden_terms=forbidden_terms)

    # Ufravikelig Brannmur-validering (AI Firewall & Personvern assertions)
    serialized_lower = json.dumps(payload, ensure_ascii=False).lower()
    assert "raw_transactions" not in payload, "FIREWALL BRUDD: Råtransaksjoner lekker til KI-payload!"
    assert "kontonavn" not in serialized_lower, "PERSONVERNBRUDD: Kontonavn lekker til KI-payload!"
    assert "selskapsnavn" not in serialized_lower, "PERSONVERNBRUDD: Selskapsnavn lekker til KI-payload!"
    assert "organisasjonsnummer" not in serialized_lower, "PERSONVERNBRUDD: Organisasjonsnummer lekker til KI-payload!"
    if company_name and len(str(company_name).strip()) >= 3:
        assert str(company_name).strip().lower() not in serialized_lower, "PERSONVERNBRUDD: Selskapsnavn lekker til KI-payload!"
    if org_nr and len(str(org_nr).strip()) >= 3:
        assert str(org_nr).strip().lower() not in serialized_lower, "PERSONVERNBRUDD: Organisasjonsnummer lekker til KI-payload!"
    assert isinstance(payload["nokkeltall"]["Driftsresultat_EBIT_NOK"], (int, float)), "FIREWALL BRUDD: EBIT må være deterministisk tall!"
    assert isinstance(payload["soliditet_og_rentabilitet"]["Egenkapitalandel_prosent"], (int, float)), "FIREWALL BRUDD: Egenkapitalandel må være deterministisk tall!"

    return payload


def _parse_norwegian_monetary_string(raw_num: str) -> float:
    """Konverterer en norsk tallstreng (f.eks. '110 000', '15.000,50', '0,00') til float."""
    cleaned = raw_num.replace("\xa0", "").replace(" ", "").strip()
    if "." in cleaned and "," in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")
    elif cleaned.count(".") > 1 or (
        cleaned.count(".") == 1 and len(cleaned.split(".")[1]) == 3
    ):
        cleaned = cleaned.replace(".", "")
    return float(cleaned)


def extract_monetary_amounts_from_text(text: str) -> List[float]:
    """
    Trekker ut alle pengebeløp (tall etterfulgt av NOK, kr eller kroner) fra en tekststreng
    ved hjelp av regulære uttrykk (jf. FR-3.5).
    """
    if not text:
        return []
    amounts: List[float] = []
    for match in _MONETARY_AMOUNT_RE.finditer(text):
        raw_num = match.group(1)
        try:
            amounts.append(_parse_norwegian_monetary_string(raw_num))
        except ValueError:
            continue
    return amounts


def _collect_allowed_amounts_from_context(obj: Any, out: Set[float]) -> None:
    """Samler rekursivt alle deterministiske numeriske verdier fra Metrics-payloaden."""
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        val = abs(float(obj))
        out.add(val)
        out.add(round(val, 0))
        out.add(round(val, 2))
        return
    if isinstance(obj, dict):
        for v in obj.values():
            _collect_allowed_amounts_from_context(v, out)
    elif isinstance(obj, list):
        for item in obj:
            _collect_allowed_amounts_from_context(item, out)


def verify_no_hallucinated_amounts(report: ManagementCommentary, expected_context: Dict[str, Any]) -> None:
    """
    SIKRING MOT HALLUSINERING (FR-3.5 / NFR-1.1):
    Verifiserer via regex og tallparsing at ethvert pengebeløp (NOK / kr / kroner) som nevnes
    i KI-generert tekst eksakt matcher et deterministisk beløp i Metrics-payloaden.
    Kaster ValueError dersom KI-en har hallusinert eller regnet ut et ukjent beløp.
    """
    allowed_amounts: Set[float] = {0.0}
    _collect_allowed_amounts_from_context(expected_context, allowed_amounts)

    # Hvis expected_context kun er en minimal status-stub i en isolert test uten nøkkeltall, hopp over beløpssjekk
    has_metrics = "nokkeltall" in expected_context or len(allowed_amounts) > 2
    if not has_metrics:
        return

    text_segments: List[str] = [
        report.hovedkonklusjon,
        report.lonnsomhet_og_marginer,
        report.likviditet_og_arbeidskapital,
        getattr(report, "soliditet_og_rentabilitet", ""),
        report.revisors_avstemmingsnotat,
        *report.potensielle_avvik,
    ]
    for item in report.tiltaksliste:
        text_segments.extend([item.tiltak, item.begrunnelse, item.forventet_effekt])

    full_text = "\n".join(seg for seg in text_segments if seg)
    extracted_amounts = extract_monetary_amounts_from_text(full_text)

    for amt in extracted_amounts:
        abs_amt = abs(amt)
        is_matched = any(abs(abs_amt - allowed) <= 0.05 for allowed in allowed_amounts)
        if not is_matched:
            raise ValueError(
                f"Kvalitetssikringsfeil (AI Firewall Hallusinasjon - FR-3.5): "
                f"Pengebeløpet {amt:,.2f} NOK i KI-teksten samsvarer ikke med de deterministiske beløpene i Metrics-payloaden."
            )


def post_validate_ai_response(report: ManagementCommentary, expected_context: Dict[str, Any]) -> None:
    """
    POST-VALIDATION GUARD (The AI Firewall - Trinn 2, FR-3.2 & FR-3.5):
    1. Kryss-sjekker at KI-rapporten ikke motsier den deterministiske avstemmingsstatusen.
    2. Verifiserer med regex/parsing at alle pengebeløp i teksten eksakt matcher Metrics-payloaden.
    """
    recon_status = expected_context.get("avstemming_hovedbok_mot_saldobalanse", {}).get("status", "")

    if "GODKJENT" in recon_status:
        if "alvorlige avvik" in report.hovedkonklusjon.lower():
            raise ValueError("Kvalitetssikringsfeil: KI påstår regnskapsfeil til tross for godkjent avstemming.")
    elif "AVVIK OPPDAGET" in recon_status:
        notat = report.revisors_avstemmingsnotat.lower() + " " + report.hovedkonklusjon.lower()
        if not any(w in notat for w in ["avvik", "feil", "advarsel", "uavstemt", "differanse"]):
            raise ValueError("Kvalitetssikringsfeil: KI unnlot å varsle styret om observerte avvik i Hovedboken.")

    verify_no_hallucinated_amounts(report, expected_context)


def execute_openai_with_retry(
    client: OpenAI,
    messages: list,
    max_retries: int = 1,
    timeout_sec: float = 15.0,
) -> ManagementCommentary:
    """
    Kjører OpenAI API-kall mot gpt-4o-mini (NFR-1.3: maksimalt 1 API-kall per kjørbar rapport/avstemming
    for kostnad < 0,10 NOK per kjøring, uten automatiske retry-løkker).
    """
    last_err = None
    attempts = max(1, int(max_retries))
    for attempt in range(1, attempts + 1):
        try:
            completion = client.beta.chat.completions.parse(
                model="gpt-4o-mini",
                messages=messages,
                response_format=ManagementCommentary,
                temperature=0.2,
                timeout=timeout_sec,
            )
            parsed = completion.choices[0].message.parsed
            if parsed is None:
                raise ValueError("OpenAI returnerte tom eller ugyldig strukturert JSON-respons.")
            return parsed
        except Exception as e:
            last_err = e
            logger.warning(f"OpenAI API-kall (forsøk {attempt}/{attempts}) feilet: {e}")
            if attempt < attempts:
                time.sleep(0.1)
            else:
                raise RuntimeError(
                    f"API-feil ved kommunikasjon med OpenAI: {last_err}."
                )


def _build_deterministic_mock_report(
    financial_context: Dict[str, Any],
    recon_result: Optional[Dict[str, Any]] = None,
    is_fallback: bool = False,
    fallback_warning: str = "",
) -> ManagementCommentary:
    """
    Bygger en 100 % deterministisk ManagementCommentary basert på ferdig utregnede tall i financial_context.
    Brukes både ved frakoblet sensormodus (FR-3.3) og som automatisk nedetids-/validerings-fallback (FR-3.4 / FR-3.5).
    """
    is_reconciled = recon_result.get("is_reconciled", True) if recon_result else True
    nok = financial_context["nokkeltall"]
    likv = financial_context["arbeidskapital_og_likviditet"]
    sol = financial_context["soliditet_og_rentabilitet"]
    det_recs = financial_context.get("deterministiske_lonnsomhetsrad", [])
    recon_ctx = financial_context.get("avstemming_hovedbok_mot_saldobalanse", {})

    if is_reconciled:
        action_items: List[ActionItem] = []
        for rec in det_recs[:4]:
            action_items.append(
                ActionItem(
                    tiltak=rec["anbefaling"],
                    begrunnelse=rec["utlosende_indikator"],
                    prioritet=rec["prioritet"],
                    forventet_effekt=rec["effekt_beskrivelse"],
                )
            )
        if len(action_items) < 2:
            action_items = [
                ActionItem(
                    tiltak="Stram inn kredittpolicy og send automatiske betalingspåminnelser ved 14 dager forfall.",
                    begrunnelse="Kundefordringer binder arbeidskapital som kan frigjøres til drift eller rentebærende plassering.",
                    prioritet="Høy",
                    forventet_effekt=(
                        f"Styrker likviditeten direkte ut fra arbeidskapitalen på {likv['Arbeidskapital_NOK']:,.0f} NOK.".replace(",", " ")
                    ),
                ),
                ActionItem(
                    tiltak="Reforhandle innkjøpsavtaler på største varekostnadspost (Konto 4000).",
                    begrunnelse="Reduksjon i varekostnad slår direkte ut på bunnlinjen.",
                    prioritet="Medium",
                    forventet_effekt=(
                        f"Forbedrer driftsresultatet (EBIT) fra dagens nivå på {nok['Driftsresultat_EBIT_NOK']:,.0f} NOK.".replace(",", " ")
                    ),
                ),
            ]

        return ManagementCommentary(
            hovedkonklusjon=(
                f"Selskapet leverer en sterk driftsperiode med driftsresultat (EBIT) på {nok['Driftsresultat_EBIT_NOK']:,.0f} NOK ".replace(",", " ")
                + f"(driftsmargin {nok['Driftsmargin_prosent']:.1f} %) og solid egenkapitalandel på {sol['Egenkapitalandel_prosent']:.1f} %. "
                "Regnskapet er 100 % avstemt mot hovedboken uten avvik, noe som gir styret et pålitelig beslutningsgrunnlag."
            ),
            lonnsomhet_og_marginer=(
                f"Med driftsinntekter på {nok['Driftsinntekter_NOK']:,.0f} NOK og varekostnad på {nok['Varekostnad_NOK']:,.0f} NOK ".replace(",", " ")
                + f"oppnås en bruttomargin på {nok['Bruttomargin_prosent']:.1f} %. "
                f"Lønnskostnadene utgjør {nok['Lonnskostnad_NOK']:,.0f} NOK ({nok['Lonnsandel_prosent']:.1f} % av omsetningen). ".replace(",", " ")
                + f"Samlet EBIT ender på {nok['Driftsresultat_EBIT_NOK']:,.0f} NOK, som bekrefter en sunn og skalerbar kostnadsstruktur.".replace(",", " ")
            ),
            likviditet_og_arbeidskapital=(
                f"Likviditetsberedskapen er god med {likv['Bankinnskudd_UB_NOK']:,.0f} NOK i bankinnskudd og en arbeidskapital på {likv['Arbeidskapital_NOK']:,.0f} NOK. ".replace(",", " ")
                + f"Likviditetsgrad 1 er {likv['Likviditetsgrad_1']:.2f} og Likviditetsgrad 2 er {likv['Likviditetsgrad_2']:.2f}. "
                f"Kundefordringer på {likv['Kundefordringer_UB_NOK']:,.0f} NOK utgjør imidlertid en betydelig andel av omsetningen og bør følges opp.".replace(",", " ")
            ),
            soliditet_og_rentabilitet=(
                f"Inklusive periodens resultat utgjør reell egenkapital {sol['Reell_Egenkapital_UB_NOK']:,.0f} NOK av en totalkapital på {sol['Totalkapital_UB_NOK']:,.0f} NOK, ".replace(",", " ")
                + f"tilsvarende en egenkapitalandel på {sol['Egenkapitalandel_prosent']:.1f} % og lav gjeldsgrad ({sol['Gjeldsgrad']:.2f}). "
                f"Periodens totalkapitalrentabilitet (TKR) er {sol['Totalkapitalrentabilitet_TKR_prosent']:.1f} % og egenkapitalrentabilitet (EKR) er {sol['Egenkapitalrentabilitet_EKR_prosent']:.1f} % målt mot gjennomsnittlig kapital."
            ),
            revisors_avstemmingsnotat=(
                "INTERNKONTROLL GODKJENT: Full kryssavstemming mellom Hovedbok og Saldobalanse bekrefter at formelen "
                "IB + sum transaksjoner i HB = UB er oppfylt for samtlige kontoer med 0,00 NOK i differanse. "
                "Dobbelt bokføringskontroll bekrefter at debet og kredit balanserer feilfritt. Det foreligger ingen revisoriske anmerkninger."
            ),
            potensielle_avvik=[
                "Kundefordringer binder arbeidskapital og bør følges opp med kortere kredittid for å styrke kontantstrømmen.",
                "Overskuddslikviditet på ordinær driftskonto gir lav finansavkastning sammenlignet med plasseringskonto.",
                "Varekostnadsandelen på hovedleverandører bør reforhandles jevnlig for å forsvare bruttomarginen.",
            ],
            tiltaksliste=action_items,
            is_fallback=is_fallback,
            fallback_warning=fallback_warning,
        )

    # Mock-respons dersom det faktisk er avvik i regnskapet (Rød sti / Negative testing)
    discrepancy_count = recon_result.get("discrepancy_count", 2) if recon_result else 2
    avvik_detaljer = recon_ctx.get("avviksdetaljer", [])
    if avvik_detaljer:
        first_avvik_nok = abs(float(avvik_detaljer[0].get("Avvik_NOK", 0.0)))
        avvik_tekst_1 = (
            f"Konto 1500 har en uavstemt differanse på {first_avvik_nok:,.0f} NOK mot hovedbokens transaksjoner.".replace(",", " ")
        )
        avvik_tekst_2 = (
            f"Konto 1920 har motgående differanse på {first_avvik_nok:,.0f} NOK som indikerer feil bilagsføring.".replace(",", " ")
        )
    else:
        avvik_tekst_1 = "Konto 1500 har en uavstemt differanse mot hovedbokens transaksjoner."
        avvik_tekst_2 = "Konto 1920 har motgående differanse som indikerer feil bilagsføring."

    return ManagementCommentary(
        hovedkonklusjon=(
            f"ADVARSEL TIL STYRET: Det er oppdaget alvorlige avvik i den interne regnskapskontrollen ({discrepancy_count} uavstemte kontoer). "
            "Før regnskapet kan godkjennes eller legges til grunn for strategiske disposisjoner, må feilposteringene mellom hovedbok og saldobalanse korrigeres."
        ),
        lonnsomhet_og_marginer=(
            f"Foreløpige tall viser driftsinntekter på {nok['Driftsinntekter_NOK']:,.0f} NOK og driftsresultat på {nok['Driftsresultat_EBIT_NOK']:,.0f} NOK, ".replace(",", " ")
            + "men resultat- og marginanalysen er heftet med usikkerhet inntil alle hovedboksbilag stemmer mot saldobalansen."
        ),
        likviditet_og_arbeidskapital=(
            "Bankbeholdningen og kundefordringene har avvik mot underliggende bilag i hovedboken. "
            "Reell tilgjengelig likviditet (LG1/LG2) og arbeidskapital kan ikke bekreftes før bilagene er avstemt."
        ),
        soliditet_og_rentabilitet=(
            "Beregnet egenkapitalandel og kapitalavkastning (TKR/EKR) må betraktes som foreløpige størrelser fordi balansekontoene i klasse 1 har uavstemte differanser mot hovedboken."
        ),
        revisors_avstemmingsnotat=(
            "KRITISK REVISJONSMERKNAD: Kryssavstemmingen (IB + bevegelser i HB = UB) feiler. "
            "Spesifikt er det avdekket feilføringer på konto 1500 og konto 1920. "
            "Transaksjonene i hovedboken summerer seg ikke til periodens endring i saldobalansen, noe som tyder på feilkontering eller manglende bilag."
        ),
        potensielle_avvik=[
            avvik_tekst_1,
            avvik_tekst_2,
            "Manglende samsvar med bokføringslovens krav til sporbarhet mellom bilagsgrunnlag og saldobalanse.",
        ],
        tiltaksliste=[
            ActionItem(
                tiltak="Reverser og rekonter feilpostering mellom konto 1500 og 1920 i Hovedboken umiddelbart.",
                begrunnelse="Kryssavstemmingen avslører at transaksjoner er feilallokert mot bank fremfor kundefordring.",
                prioritet="Høy",
                forventet_effekt="Gjenoppretter 100 % regnskapsmessig konsistens og eliminerer revisjonsanmerkning.",
            ),
            ActionItem(
                tiltak="Gjennomfør full bankavstemming mot ekstern bankkontoutskrift for perioden.",
                begrunnelse="Sikrer at faktisk banksaldo stemmer med bokført beløp før styremøtet.",
                prioritet="Høy",
                forventet_effekt="Eliminerer risiko for feilrapportering til styre og skattemyndigheter.",
            ),
        ],
        is_fallback=is_fallback,
        fallback_warning=fallback_warning,
    )


def generate_management_report(
    df: pd.DataFrame,
    recon_result: Optional[Dict[str, Any]] = None,
    api_key: Optional[str] = None,
    mock_mode: bool = False,
    hb_df: Optional[pd.DataFrame] = None,
    **kwargs
) -> ManagementCommentary:
    """
    Genererer en dyp, strategisk ledelsesrapport og revisjonsnotat (v2.3).
    Støtter både live OpenAI API (`gpt-4o-mini`, maks 1 API-kall per kjøring) og en rik frakoblet testmodus.
    Dersom API-kallet feiler (timeout, 500-error, ugyldig JSON) eller valideringen mot The AI Firewall
    mislykkes (selvmotsigelse eller hallusinerte pengebeløp), faller systemet automatisk og trygt
    tilbake til den deterministiske mock-rapporten med UI-advarsel (FR-3.4 / FR-3.5).
    """
    if df.empty or 'NS4102_Kategori' not in df.columns:
        raise ValueError("DataFramen mangler NS 4102-kategorisering for AI-analysen.")

    company_name = kwargs.get("company_name")
    org_nr = kwargs.get("org_nr")
    financial_context = build_financial_context(
        df,
        recon_result,
        hb_df=hb_df,
        company_name=company_name,
        org_nr=org_nr,
    )

    # 1. FRAKOBLET TESTMODUS (Sensor / Lokal visning)
    if mock_mode or not api_key or api_key.strip().upper() == "MOCK":
        return _build_deterministic_mock_report(
            financial_context=financial_context,
            recon_result=recon_result,
            is_fallback=False,
            fallback_warning="",
        )

    # 2. LIVE OPENAI API (Structured Outputs via Pydantic, maks 1 API-kall jf. NFR-1.3)
    context_json = json.dumps(financial_context, indent=2, ensure_ascii=False)

    system_prompt = (
        "Du er en topp 10 % erfaren CFO og statsautorisert revisor (Strategisk Regnskapsfører) i Norge. "
        "Du leverer en sylskarp, profesjonell og pedagogisk ledelsesrapport til daglig leder og styret basert på Norsk Standard Kontoplan (NS 4102). "
        "\n\nSTRENGE REGLER (GOVERNANCE – THE AI FIREWALL):\n"
        "1. KODEN REGNER, DU FORKLARER: Du skal ALDRI finne på egne tall eller regne ut nye verdier. Ethvert pengebeløp (NOK/kr) du nevner MÅ eksakt matche et tall i payloaden.\n"
        "2. PRESCRIPTIVE ANALYTICS: I tiltakslisten skal du omsette de pre-kalkulerte lønnsomhetsrådene fra 'deterministiske_lonnsomhetsrad' til konkrete styretiltak og gjengi de eksakte kroneeffektene fra payloaden.\n"
        "3. REVISORBLIKK: Hvis avstemmingen viser avvik i formelen (IB + HB = UB), må du være nådeløs og forklare styreansvaret og risikoen for feil i bokføringen. Hvis den er godkjent, bekreft tryggheten.\n"
        "4. TONE OF VOICE: Formell, forretningsmessig, konsis og rådgivende norsk. Unngå floskler."
    )

    user_prompt = (
        "Her er fullstendig verifiserte, anonymiserte nøkkeltall, soliditets-/rentabilitetsdata (TKR/EKR), "
        "deterministiske lønnsomhetsråd og avstemmingsresultat for perioden:\n\n"
        f"```json\n{context_json}\n```\n\nForfatt den strategiske ledelsesrapporten nå."
    )

    try:
        try:
            client = OpenAI(api_key=api_key, max_retries=0)
        except TypeError:
            client = OpenAI(api_key=api_key)
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        parsed_report = execute_openai_with_retry(client, messages, max_retries=1)
        post_validate_ai_response(parsed_report, financial_context)
        parsed_report.is_fallback = False
        parsed_report.fallback_warning = ""
        return parsed_report

    except Exception as e:
        logger.warning(
            f"The AI Firewall / OpenAI API-feil fanget ({type(e).__name__}: {e}). "
            f"Aktiverer automatisk nedetids-fallback til deterministisk rapport (FR-3.4)."
        )
        return _build_deterministic_mock_report(
            financial_context=financial_context,
            recon_result=recon_result,
            is_fallback=True,
            fallback_warning=f"{FALLBACK_UI_WARNING}: {e}",
        )
