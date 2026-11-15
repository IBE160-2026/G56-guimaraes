# Product Requirements Document (PRD)
## Ledelsesrapport og forenklet kontroll av regnskap med KI

---

## 1. Dokumentkontroll

| Felt | Verdi |
|:---|:---|
| **Dokument-ID** | PRD-01 |
| **Versjon** | v2.3 |
| **Dato** | 2026-11-12 |
| **Eier** | Victor Guimaraes / Gruppe G56 (IBE160 Programmering med KI, Høgskolen i Molde) |
| **Status** | Godkjent (v2.3 – Faseinndelt Scope MVP vs. V2, Systemoppførsel uten Kodenavn, Datahåndtering & Personvern, AI Firewall Feilhåndtering, Hallusineringssikring & LLM-kostnadsstyring) |
| **Kildegrunnlag** | `product-brief.md` (revidert v1), `docs/01_analysis/AVVIK_FRA_PROPOSAL.md`, `docs/00_course_and_brief/sensorveiledning.md` |
| **Utviklingsverktøy** | Google Gemini Antigravity (BMAD / AiDD) |
| **Runtime-LLM** | OpenAI `gpt-4o-mini` (maks 1 API-kall per rapport/avstemming, kostnad $< 0,10$ NOK per kjøring, kun tekst via Pydantic Structured Outputs) + lokal Mock-modus |

### Kontrakt og styringsregel (K1: Prosess og KI-styring)
Denne PRD-en er den overordnede kravspesifikasjonen og kontrakten mellom prosjekteier og utviklingsagenter. Ingen annen agent, UX-fil eller arkitekturfil har myndighet til å omdefinere hva produktet er eller utvide omfanget. **Kodingsagenten skal stoppe umiddelbart og be om avklaring dersom et spørsmål, grensesnitt eller forretningskrav ikke er besvart i denne PRD-en.**

Kjerneprinsippet for applikasjonen er ufravikelig:
> **Koden regner, KI-en forklarer (The AI Firewall).**

All matematikk, balansekontroll ($\sum \text{Debet} = \sum \text{Kredit}$), kryssavstemming ($\text{IB} + \Delta \text{HB} = \text{UB}$) og nøkkeltallsberegning skal utføres deterministisk av systemet. Språkmodellen skal kun motta ferdig utregnede, anonymiserte nøkkeltall og verifiserte avvik.

---

## 2. Problem, Bruker og Suksesskriterier

### 2.1 Problemet
Økonomisk rapportering og internkontroll i små og mellomstore bedrifter (SMB) preges av manuelle prosesser. Standardrapporter fra regnskapssystemer som Fiken, Tripletex og Xero viser historiske tall hver for seg, men forklarer ikke *hvorfor* tallene svinger. Når en daglig leder forbereder seg til styremøte, må vedkommende manuelt bla i hovedboken, kryssjekke bilag i regneark og skrive ledelseskommentarer for hånd. Samtidig oppdages feilkonteringer eller ubalanser ofte for sent fordi bedriften mangler en automatisert rutine som kontrollerer at transaksjonene i hovedboken (HB) faktisk summerer seg opp til endringen mellom inngående balanse (IB) og utgående balanse (UB) i saldobalansen (SB).

### 2.2 Målgruppe (Brukere)
* **Primærbruker:** Daglig leder i en SMB uten egen økonomiavdeling eller interncontroller, som trenger rask, pålitelig kvalitetssikring av periodetallene og en presentasjonsklar styrepakke (PDF og HTML) uten manuell regneark-avstemming.
* **Sekundærbruker:** Ekstern regnskapsfører eller økonomisk rådgiver som betjener flere SMB-klienter og ønsker å automatisere rutinekontrollen mellom hovedbok og saldobalanse ved månedsavslutning.
* **Evaluator:** Sensor i IBE160 som skal klone repositoriet og kjøre hele verdikjeden lokalt uten API-nøkkel eller betalte tjenester.

### 2.3 Funksjonelle og testbare suksesskriterier
1. **Balansekontroll:** En saldobalanse eller hovedbok der $\sum \text{Debet} \neq \sum \text{Kredit}$ (utover flyttallstoleranse $\le 0,01$ NOK) skal umiddelbart flagges med synlig feilmelding og nøyaktig differanse, og videre rapportgenerering skal blokkeres.
2. **Kryssavstemming (HB mot SB):** For hver konto skal systemet kontrollere at $\text{IB} + \sum(\text{Debet}_{\text{HB}} - \text{Kredit}_{\text{HB}}) = \text{UB}$. Ved avvik skal den spesifikke kontoen flagges med kontonummer, kontonavn og nøyaktig feilbeløp.
3. **Mapping til NS 4102:** Standard 4-sifrede norske kontonumre skal mappes deterministisk til sine respektive kontoklasser etter Norsk Standard Kontoplan (NS 4102).
4. **Deterministiske nøkkeltall (CFO-pakke):** Systemet skal beregne driftsinntekter, varekostnad, bruttofortjeneste, bruttomargin, lønnskostnad, lønnsandel, andre driftskostnader, samlede driftskostnader, driftsresultat (EBIT), driftsmargin, ordinært resultat, bankinnskudd, kundefordringer, leverandørgjeld, arbeidskapital, likviditetsgrad 1 og 2, reell egenkapital (inkl. udisponert mellombalanse-resultat), egenkapitalandel, gjeldsgrad, totalkapitalrentabilitet (TKR) og egenkapitalrentabilitet (EKR) deterministisk uten bruk av språkmodell.
5. **Hovedbok-drilldown, lønnsomhetsmotor og SQLite-historikk:** Brukeren skal kunne drille ned fra kontonivå til enkelttransaksjoner med løpende saldo og bilagsinspektør, få deterministisk beregnet NOK-lønnsomhetspotensial mot SMB-normer, og sammenligne historiske perioder basert på verifiserte, aggregerte analyseresultater og nøkkeltall lagret i en lokal, git-ignorert SQLite-database (`data/g56_accounting.db`) med SHA-256-deduplikasjon og mulighet til å slette all historikk.
6. **Strukturert KI-ledelseskommentar, hallusineringssikring og personvern:** Til OpenAI (`gpt-4o-mini`, maks 1 API-kall per kjørbar rapport/avstemming til under 0,10 NOK per kjøring) skal det kun sendes aggregerte nøkkeltall og prosentvise avvik. Selskapsnavn, organisasjonsnummer, kontonavn, enkelttransaksjoner og personopplysninger skal strippes før payload sendes til LLM, som returnerer et strukturert ledelsesnotat på formelt norsk validert mot skjemaet `ManagementCommentary`. Ethvert pengebeløp i KI-teksten skal verifiseres (regex/parsing) mot de deterministiske beløpene i Metrics-payloaden, og ved API-feil eller valideringsbrudd i *The AI Firewall* skal systemet automatisk falle tilbake til en deterministisk mock-rapport med UI-advarsel om at `KI-tjenesten er midlertidig utilgjengelig`.
7. **Frakoblet sensormodus (Mock KI):** Sensor skal kunne kjøre applikasjonen 100 % lokalt og offline med eksempeldataene i `data/sample/` uten OpenAI API-nøkkel.
8. **To-formats styrepakke i minnet (PDF og HTML):** Brukeren skal kunne laste ned styrepakken både som PDF (`Styrepakke_Ledelsesrapport.pdf`) og som én selvstendig HTML-fil (`Styrepakke_Ledelsesrapport.html`), generert in-memory (`io.BytesIO`) fra nøyaktig samme verifiserte datagrunnlag.
9. **Responstid:** Hele løpet fra filopplasting til ferdig skjermrapport og eksport skal utføres på under 5 sekunder ved lokal kjøring i testmodus.

---

## 3. Scope (Avgrensning)

Prosjektets leveranseomfang er strukturert i to tydelige faser for å skille den obligatoriske kjerneflyten (MVP) fra sekundære analytiske utvidelser (V2), etterfulgt av funksjonalitet som er eksplisitt utelatt.

### 3.1 Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering, Epic 1–4)
* **Data i bevegelse (Filinntak i minnet):** Opplastede Saldobalanse- (SB) og Hovedbok-filer (HB) i CSV- (`,`, `;`, `\t`) og Excel-format (`.xlsx`) skal alltid behandles in-memory (`io.BytesIO`) av sikkerhetshensyn uten at råfiler mellomlagres på disk, inkludert håndtering av norske tallformater (`100 000,00`), kolonnenormalisering og validering av påkrevde kolonner.
* **Deterministisk internkontroll:**
  * Dobbelt bokføringskontroll ($\sum \text{Debet} = \sum \text{Kredit}$) skal utføres i både SB og HB før videre behandling tillates.
  * Kryssavstemming av bevegelse ($\text{IB} + \text{netto HB-bevegelse} = \text{UB}$) skal utføres per konto på tvers av SB og HB.
* **NS 4102-mapping og kjerne-nøkkeltall:** Systemet skal klassifisere 4-sifrede norske kontoer (1xxx–8xxx) og utføre deterministisk utregning av sentrale resultat- og balansenøkkeltall.
* **KI-integrasjon med The AI Firewall (Epic 3 – KI-Rådgiver):** Språkmodellen (`gpt-4o-mini`, maks 1 API-kall per kjørbar rapport/avstemming for kostnad $< 0,10$ NOK) skal levere strukturert utdata validert mot `ManagementCommentary`, sikret med inngangs- og utgangskontroller, anonymisert payload, regex/parsing-verifisering av alle pengebeløp mot Metrics-payloaden (sikring mot hallusinering), automatisk feilhåndtering med nedetids-fallback til deterministisk mock-rapport og UI-advarsel (`KI-tjenesten er midlertidig utilgjengelig`), samt en komplett frakoblet testmodus (Mock KI).
* **Dashboard-visning og PDF-eksport:** Brukergrensesnittet skal tilby valg av innebygde eksempeldatasett (Grønn sti: balansert / Rød sti: med avvik) eller egen filopplasting, visning av kontrollstatus, nøkkeltall og KI-analyse, samt generering av en nedlastbar PDF-styrepakke in-memory (`io.BytesIO`).
* **Syntetiske testdata:** Systemet skal inkludere eksempelfiler med kjent fasit i `data/sample/`.

### 3.2 Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress, Epic 5–8)
* **Selvstendig HTML-eksport (Epic 5):** Systemet skal generere en selvstendig HTML-styrepakke in-memory (`io.BytesIO`) med innebygd stilark som kan åpnes direkte i nettleser uten nettverkstilgang.
* **Datahåndteringspolicy for historikk i lokal SQLite (Epic 6):**
  * **Data i bevegelse:** Opplastede CSV/Excel-filer og genererte PDF/HTML-rapporter skal alltid behandles in-memory (`io.BytesIO`) av sikkerhetshensyn uten at rå opplastingsfiler lagres på filsystemet.
  * **Data i hvile:** Kun verifiserte, aggregerte analyseresultater og nøkkeltall skal lagres lokalt i SQLite (`data/g56_accounting.db`, ekskludert fra versjonskontroll) for historikk- og trendanalyse, med automatisk SHA-256-deduplikasjon av identiske analyser.
  * **Sensitiv data (Sletting):** Brukergrensesnittet skal ha en uttrykkelig «Slett all historikk»-knapp som lar brukeren tømme den lokale SQLite-databasen fullstendig (jf. FR-8.3).
* **Utvidet CFO-nøkkeltallspakke, hovedbok-utforsker og lønnsomhetsmotor (Epic 7):** Systemet skal utføre fortegnsnormalisering for kreditsaldoer i NS 4102 klasse 2 og beregne reell mellombalanse-egenkapital (bokført EK + udisponert perioderesultat), Lønnsandel, Likviditetsgrad 2, Egenkapitalandel, Gjeldsgrad, Totalkapitalrentabilitet (TKR) og Egenkapitalrentabilitet (EKR), samt tilby konto-drilldown med løpende saldo fra IB til UB, bilagsinspektør og regelbaserte lønnsomhetsråd med eksakt NOK-potensial.
* **Flersides navigasjon og utvidet styrepakke (Epic 8):** Applikasjonen skal organiseres i 4 dedikerte arbeidsflater (*Opplasting & Kontroll*, *Finansiell Analyse & HB*, *KI-Rådgiver & Eksport*, *Historikk & Trendanalyse*) og inkludere soliditet, rentabilitet og lønnsomhetspotensial i PDF- og HTML-styrepakken.

### 3.3 Eksplisitt utenfor scope
* **Ingen utskifting av Streamlit:** Brukergrensesnittet skal ikke byttes ut med en frittstående webapplikasjon eller Single Page Application (SPA). HTML-leveransen er kun en nedlastbar rapportfil i tillegg til PDF.
* **Ingen eksterne ressurser i HTML:** Ingen eksterne diagram-biblioteker fra CDN, ingen eksterne stilark eller fonter, og ingen JavaScript-beregninger.
* **Ingen reskontro eller operative tilleggskilder:** Kundereskontro, leverandørreskontro, CRM-data, timelister og ESG-rapportering er utelatt (begrunnet i `docs/01_analysis/AVVIK_FRA_PROPOSAL.md`).
* **Ingen SAF-T (XML):** Kompleks XML-parsing av SAF-T Financial er lagt utenfor omfanget.
* **Ingen flervaluta:** Kun NOK støttes.
* **Ingen direkte ERP-API eller Altinn:** Ingen direkte integrasjon mot Fiken/Tripletex API eller innsending til Altinn/Skatteetaten.
* **Ingen autentisering eller betaling:** Ingen brukerinnlogging, rollebasert tilgang eller betalingsløsning.
* **Ingen chatbot:** Ingen fritekst-chat mot regnskapet.

---

## 4. Epics og Brukerhistorier (User Stories)

### Scope-inndeling og Prioritering av Epics

For å opprettholde streng scope-disiplin og tydeliggjøre hva som er den kritiske kjerneleveransen opp mot nedprioriterbare videreutviklinger (jf. Tilbakemelding pkt. 4.1), er prosjektets 8 Epics strukturert i to klart adskilte faser:

1. **Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering) — Epic 1 til Epic 4:**
   Dekker den forretningskritiske ende-til-ende-flyten som *må* være på plass ved lansering. Fasen sikrer at norske regnskapsfiler kan leses inn i minnet og valideres (Epic 1), at balanse og kryssavstemming mellom Hovedbok og Saldobalanse samt NS 4102-mapping utføres 100 % deterministisk (Epic 2), at språkmodellen kun mottar anonymiserte nøkkeltall over *The AI Firewall* med full frakoblet sensormodus (Epic 3), og at sluttbrukeren kan eksportere en kvalitetssikret PDF-styrepakke (Epic 4).
2. **Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress) — Epic 5 til Epic 8:**
   Dekker verdiskapende tilleggsfunksjonalitet som bygger videre på den verifiserte kjerneflyten fra Fase 1 uten å endre regnskapsreglene eller *The AI Firewall*. Fasen omfatter HTML-eksport (Epic 5), lokal SQLite-historikk for data i hvile (Epic 6), utvidet CFO-analyse med hovedbok-drilldown og lønnsomhetsmotor (Epic 7), samt flersides arbeidsflyt og sletting av historikk (Epic 8). Disse utvidelsene er lavere prioritert enn MVP og kan kuttes eller forenkles ved tidspress uten at kjerneleveransen kompromitteres.

---

### Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)

#### Epic 1: Dataopptak og Validering
*Mål: Sikre robust in-memory inntak av norske regnskapsfiler (data i bevegelse), normalisering av kolonnenavn og umiddelbar matematisk kontroll av dobbelt bokføring.*

* **Story 1.1: Sikker in-memory filopplasting (Data i bevegelse) og norsk formatnormalisering**
  * **Brukerhistorie:** Som daglig leder ønsker jeg at opplastede Saldobalanse- (SB) og Hovedbok-filer (HB) i CSV- eller Excel-format alltid behandles in-memory (`io.BytesIO`) av sikkerhetshensyn, slik at jeg kan kontrollere norske regnskapsformater uten manuell filkonvertering og uten at rå regnskapsfiler mellomlagres på disk.
  * **Kravkobling:** FR-1.1, FR-1.2, NFR-3.1, NFR-5.1
  * **Testbare akseptkriterier:**
    1. **Data i bevegelse:** Opplastede CSV-filer (med komma `,`, semikolon `;` eller tabulator `\t` som skilletegn og nordiske tegnsett) og Excel-filer (`.xlsx`) skal alltid behandles in-memory (`io.BytesIO`) av sikkerhetshensyn, uten at råfiler skrives til disk.
    2. Systemet skal konvertere norske tallformater med mellomrom eller punktum som tusenskilletegn og komma som desimaltegn (som `100 000,00` og `15.000,25`) feilfritt til numeriske desimaltall.
    3. Systemet skal normalisere kolonnevarianter fra norske regnskapssystemer (som `Kontonr`, `Konto ID`, `Debetbeløp`, `Kreditbeløp`, `IB Beløp` og `UB Beløp`) til standardnavnene `Konto`, `Kontonavn`, `Debet`, `Kredit`, `IB` og `UB`.
    4. Systemet skal validere at kolonnene `Konto`, `IB`, `UB`, `Debet` og `Kredit` eksisterer (henholdsvis for saldobalanse og hovedbok), og avvise tomme eller ufullstendige filer med en forståelig norsk feilmelding.
  * **Status:** Implementert

* **Story 1.2: Dobbelt bokføringskontroll ($\sum \text{Debet} = \sum \text{Kredit}$)**
  * **Brukerhistorie:** Som regnskapsfører eller daglig leder ønsker jeg at systemet umiddelbart stopper prosesseringen dersom $\sum \text{Debet} \neq \sum \text{Kredit}$ i Saldobalansen eller Hovedboken, slik at jeg aldri rapporterer på et matematisk ubalansert regnskap.
  * **Kravkobling:** FR-1.3
  * **Testbare akseptkriterier:**
    1. Systemet skal kontrollere at summen av debet er lik summen av kredit i både Saldobalanse og Hovedbok, og godkjenne balansen når differansen mellom $\sum \text{Debet}$ og $\sum \text{Kredit}$ er innenfor flyttallstoleransen $\le 0,01$ NOK.
    2. Ved differanse $> 0,01$ NOK skal systemet avvise regnskapet med en tydelig norsk balansefeilmelding og vise nøyaktig differansebeløp med to desimaler.
    3. Brukergrensesnittet skal blokkere videre nøkkeltallsberegning, KI-analyse og rapporteksport dersom Saldobalanse eller Hovedbok ikke er i balanse.
  * **Status:** Implementert

---

#### Epic 2: Kryssavstemming og NS 4102-mapping
*Mål: Verifisere logisk konsistens mellom transaksjonslogg (HB) og saldobalanse (SB), klassifisere kontoer etter NS 4102 og beregne deterministiske nøkkeltall.*

* **Story 2.1: Kryssavstemming mellom Hovedbok og Saldobalanse ($\text{IB} + \Delta \text{HB} = \text{UB}$)**
  * **Brukerhistorie:** Som daglig leder ønsker jeg at systemet automatisk kontrollerer at $\text{IB} + \sum(\text{Debet}_{\text{HB}} - \text{Kredit}_{\text{HB}}) = \text{UB}$ for samtlige kontoer på tvers av SB og HB, slik at feilkonteringer eller manglende bilag avdekkes med kontonummer og beløp før styremøtet.
  * **Kravkobling:** FR-2.1, FR-2.2
  * **Testbare akseptkriterier:**
    1. Systemet skal sammenstille samtlige kontoer på tvers av Saldobalanse og Hovedbok gjennom en fullstendig kobling av kontolister, slik at kontoer som kun eksisterer i én av kildene alltid fanges opp i kontrollen.
    2. For et balansert og konsistent datasett der inngående balanse pluss netto hovedboksbevegelse tilsvarer utgående balanse på alle kontoer, skal systemet bekrefte at regnskapet er avstemt med null avvik.
    3. Ved uoverensstemmelser ($> 0,01$ NOK) mellom IB + netto HB-bevegelse og UB skal systemet markere regnskapet som ikke avstemt og produsere en avviksoversikt som viser samtlige avvikende kontoer med kontonummer, kontonavn, inngående balanse, netto hovedboksbevegelse, beregnet utgående balanse, faktisk utgående balanse og nøyaktig avviksbeløp.
  * **Status:** Implementert

* **Story 2.2: Mapping til NS 4102 og deterministisk nøkkeltallsberegning**
  * **Brukerhistorie:** Som daglig leder ønsker jeg at kontoene klassifiseres etter NS 4102 og at resultat- og balansenøkkeltall beregnes deterministisk av systemet, slik at nøkkeltallene er 100 % etterprøvbare og fri for KI-hallusinasjoner.
  * **Kravkobling:** FR-2.3, FR-2.4
  * **Testbare akseptkriterier:**
    1. Systemet skal klassifisere 4-sifrede norske kontonumre deterministisk etter Norsk Standard Kontoplan (NS 4102): `1xxx` som Eiendeler, `2xxx` som Egenkapital og Gjeld, `3xxx` som Salgs- og Driftsinntekt, `4xxx–7xxx` som Driftskostnader, `8xxx` som Finans og Skatt, og øvrige kontonumre som udefinerte.
    2. Systemet skal deterministisk beregne driftsinntekter, varekostnad, bruttofortjeneste, bruttomargin, lønnskostnad, andre driftskostnader, samlede driftskostnader, driftsresultat (EBIT), driftsmargin, ordinært resultat, bankinnskudd, kundefordringer, leverandørgjeld, arbeidskapital og likviditetsgrad 1.
    3. For det balanserte referansedatasettet (`saldobalanse_balansert.csv`) skal systemets beregning gi driftsinntekter på 200 000 NOK, samlede driftskostnader på 90 000 NOK, driftsresultat (EBIT) på 110 000 NOK og en driftsmargin på 55,0 %.
  * **Status:** Implementert

---

#### Epic 3: KI-Rådgiver (KI-rapportering, The AI Firewall og Frakoblet Sensormodus)
*Mål: Produsere et strukturert, skjemavalidert ledelsesnotat over The AI Firewall med anonymisert payload, verifisering mot beløpshallusinering, feilsikker nedetids-fallback til mock-rapport og fullverdig lokal testmodus uten API-nøkkel.*

* **Story 3.1: Strukturert KI-ledelsessammendrag og personvern via The AI Firewall**
  * **Brukerhistorie:** Som daglig leder ønsker jeg et strukturert ledelsesnotat på norsk (CFO-tone) med hovedkonklusjon, lønnsomhetsanalyse, likviditetsvurdering, revisors avstemmingsnotat, faresignaler og prioritert tiltaksliste, uten at sensitiv selskaps- eller transaksjonsdata sendes til ekstern språkmodell.
  * **Kravkobling:** FR-3.1, FR-3.2, FR-3.4, FR-3.5, NFR-1.1, NFR-1.3, NFR-3.2
  * **Testbare akseptkriterier:**
    1. **Anonymisert LLM Payload:** Til OpenAI (`gpt-4o-mini`, maksimalt 1 API-kall per kjørbar rapport/avstemming med kostnad under 0,10 NOK per kjøring) skal det kun sendes aggregerte nøkkeltall og prosentvise avvik. Selskapsnavn, organisasjonsnummer, kontonavn, råtransaksjoner og personopplysninger skal strippes før payload sendes til LLM.
    2. Både live API-kall og lokal testmodus skal levere et strukturert ledelsesnotat validert mot skjemaet `ManagementCommentary`.
    3. Systemet skal ettervalidere KI-responsen mot den deterministiske avstemmingsstatusen, slik at generert tekst aldri kan friskmelde et regnskap der kryssavstemmingen har avdekket avvik.
  * **Status:** Implementert

* **Story 3.2: Frakoblet sensormodus (Mock KI)**
  * **Brukerhistorie:** Som sensor ønsker jeg å kjøre hele applikasjonen lokalt uten OpenAI API-nøkkel via en forhåndsvalgt testmodus-bryter, slik at jeg kan verifisere både grønn sti (balansert) og rød sti (avvik i hovedbok) helt frakoblet.
  * **Kravkobling:** FR-3.3, NFR-1.2
  * **Testbare akseptkriterier:**
    1. Når frakoblet testmodus er aktivert i brukergrensesnittet eller API-nøkkel mangler, skal applikasjonen ikke utføre eksterne nettverkskall.
    2. Når regnskapet er avstemt uten avvik, skal systemet levere et godkjent ledelsesnotat; når kryssavstemmingen har avdekket feil, skal systemet levere et ledelsesnotat med eksplisitt advarsel i hovedkonklusjonen og en redegjørelse for de avdekkede kontoavvikene i revisors avstemmingsnotat.
  * **Status:** Implementert

* **Story 3.3: Feilhåndtering, nedetids-fallback og sikring mot hallusinering i The AI Firewall**
  * **Brukerhistorie:** Som daglig leder ønsker jeg at systemet automatisk verifiserer alle pengebeløp i KI-teksten mot de deterministiske nøkkeltallene og faller trygt tilbake til en deterministisk mock-rapport med tydelig varsling dersom OpenAI-API-et feiler eller *The AI Firewall*-valideringen bryter sammen, slik at applikasjonen aldri krasjer eller presenterer hallusinerte tall for styret.
  * **Kravkobling:** FR-3.4, FR-3.5, NFR-1.1, NFR-1.3
  * **Testbare akseptkriterier:**
    1. **Feilhåndtering & Nedetid (FR-3.4):** Dersom API-kallet til OpenAI feiler (timeout, 500-error, ugyldig JSON) eller valideringen mot The AI Firewall mislykkes, skal applikasjonen ikke krasje. I stedet skal systemet automatisk falle tilbake til en deterministisk mock-rapport med en tydelig UI-advarsel om at 'KI-tjenesten er midlertidig utilgjengelig'.
    2. **Sikring mot hallusinering (FR-3.5):** Systemet skal verifisere (regex/parsing) at ethvert pengebeløp som nevnes i KI-generert tekst eksakt matcher de deterministiske beløpene i Metrics-payloaden. Ved feil skal teksten forkastes, og systemet skal falle tilbake til den deterministiske mock-rapporten i henhold til FR-3.4.
  * **Status:** Implementert

---

#### Epic 4: PDF-styrepakke og Dashboard-visning
*Mål: Presentere kontrollstatus, nøkkeltall og KI-analyse oversiktlig i brukergrensesnittet og levere en nedlastbar PDF-rapport.*

* **Story 4.1: Nedlasting av PDF-styrepakke i minnet**
  * **Brukerhistorie:** Som daglig leder ønsker jeg å laste ned en ferdig formatert PDF-rapport med tittel, avstemmingsstatus, ledelsesanalyse, faresignaler og tiltakstabell, slik at jeg kan distribuere en utskriftsklar styrepakke.
  * **Kravkobling:** FR-4.1, FR-4.2, NFR-3.1
  * **Testbare akseptkriterier:**
    1. Systemet skal generere PDF-rapporten in-memory (`io.BytesIO`) uten å lagre rapportfilen på disk, støtte norske spesialtegn (`ÆØÅ`) og store tall, og levere et gyldig PDF-dokument.
    2. Brukergrensesnittet skal tilby direkte nedlasting av rapporten med filnavnet `Styrepakke_Ledelsesrapport.pdf`.
  * **Status:** Implementert

---

### Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress)

#### Epic 5: Presentasjonsklar HTML-styrepakke
*Mål: Levere en selvstendig, responsiv og offline-klar HTML-styrepakke fra nøyaktig samme verifiserte datakilde som PDF-en, uten å endre regnskapskjernen.*

* **Story 5.1: Nedlasting av selvstendig HTML-styrepakke i minnet**
  * **Brukerhistorie:** Som daglig leder vil jeg laste ned én selvstendig HTML-fil (med samme innhold som PDF: tittel, nøkkeltall, avstemmingsstatus, avvikstabell og ledelsesnotat) slik at jeg kan åpne styrepakken direkte i en nettleser på PC, nettbrett eller mobil uten Streamlit og uten ekstern CSS/JS.
  * **Kravkobling:** FR-5.1, FR-5.2, FR-5.3, FR-5.4, FR-5.5, FR-5.6, NFR-3.1
  * **Testbare akseptkriterier:**
    1. **Rendyrket presentasjon uten forretningslogikk (K5):** HTML-eksporten skal kun utføre formatering og presentasjon av ferdig verifiserte analysedata, uten egne regnskapsberegninger.
    2. **In-memory og selvforsynt (Data i bevegelse):** Systemet skal generere et selvstendig HTML5-dokument in-memory (`io.BytesIO`) kodet i UTF-8 med norsk språkattributt og innebygd stilark, uten eksterne skript- eller stilark-avhengigheter og uten diskskriving.
    3. **Tallkonsistens:** Alle nøkkeltall, avstemmingsresultater og KI-kommentarer skal hentes uendret fra samme ferdigberegnede datagrunnlag som PDF-rapporten. Ingen tall skal beregnes i HTML, JavaScript eller av språkmodellen.
    4. **Visuell status, kontrast og responsivitet (K4):**
       * Rapporten skal vise grønn statusboks (`#16a34a` / bakgrunn `#f0fdf4`, tekst `#14532d`) når regnskapet er avstemt uten avvik, med tydelig tomtilstand for avvikstabellen.
       * Rapporten skal vise rød varselboks (`#b91c1c` / bakgrunn `#fef2f2`, tekst `#7f1d1d`) når kryssavstemmingen viser avvik, etterfulgt av en fullstendig avvikstabell per konto.
       * Layouten skal være responsiv for smale skjermer, utskriftsvennlig og tilfredsstille WCAG 2.1 AA-kontrastkrav ($\ge 4,5:1$).
    5. **XSS-sikring og norske spesialtegn (K3 / K5):** All dynamisk tekst i rapporten skal renses mot kodeinjeksjon (XSS) via HTML-escaping før visning, og norske spesialtegn (`ÆØÅ`) skal gjengis feilfritt i UTF-8.
    6. **Nedlasting i brukergrensesnittet:** Brukergrensesnittet skal tilby en nedlastingsknapp for HTML-styrepakken (`Styrepakke_Ledelsesrapport.html`) side om side med PDF-nedlastingsknappen.
    7. **Verifikasjon mot råtransaksjoner (K3):** HTML-rapporten skal aldri eksponere rå transaksjonslinjer eller enkeltbilag fra Hovedboken.
  * **Status:** Implementert

---

#### Epic 6: Lokal SQLite-Historikk for Data i Hvile
*Mål: Lagre kun verifiserte, aggregerte analyseresultater og nøkkeltall lokalt i SQLite for historikk- og trendanalyse uten ekstern server (Kriterium 6), med SHA-256-deduplikasjon og full slettemulighet.*

* **Story 6.1: Lagring av verifiserte, aggregerte analyseresultater i lokal SQLite (Data i hvile)**
  * **Brukerhistorie:** Som daglig leder ønsker jeg at kun verifiserte, aggregerte analyseresultater og nøkkeltall lagres lokalt i en SQLite-database, slik at jeg kan gjennomføre historikk- og trendanalyse på tvers av perioder uten at rå regnskapsfiler lagres på disk.
  * **Kravkobling:** FR-6.1, FR-6.2, FR-8.3, NFR-3.1
  * **Testbare akseptkriterier:**
    1. **Data i hvile:** Systemet skal kun lagre verifiserte, aggregerte analyseresultater og nøkkeltall lokalt i SQLite (`data/g56_accounting.db`, ekskludert fra git) for historikk- og trendanalyse.
    2. Systemet skal automatisk deduplisere identiske opplastinger ved hjelp av SHA-256-fingeravtrykk slik at duplikate analyser unngås.
    3. Ved sletting av en enkeltanalyse eller full tømming av historikk skal samtlige tilhørende poster i databasen fjernes fullstendig via relasjonell kaskadesletting.
  * **Status:** Implementert

---

#### Epic 7: Utvidet CFO-Nøkkeltallspakke og Hovedbok-Drilldown
*Mål: Utvide fra kontrollverktøy til komplett CFO-innsikt med likviditet, soliditet, rentabilitet og bilagsnivå-drilldown i Hovedbok.*

* **Story 7.1: Deterministisk CFO KPI-pakke, HB-drilldown og regelbasert lønnsomhetsmotor**
  * **Brukerhistorie:** Som daglig leder ønsker jeg å se Likviditetsgrad 1 og 2, Egenkapitalandel (inkl. mellombalanse-resultat), TKR/EKR, drille ned på enkeltkontoer og bilag med løpende saldo, og få eksakt beregnet NOK-lønnsomhetspotensial mot SMB-normer.
  * **Kravkobling:** FR-7.1, FR-7.2, FR-7.3
  * **Testbare akseptkriterier:**
    1. Systemet skal normalisere kreditsaldoer i NS 4102 klasse 2 og beregne Likviditetsgrad 2, Egenkapitalandel (inkl. udisponert mellombalanse-resultat), Gjeldsgrad, Totalkapitalrentabilitet (TKR) og Egenkapitalrentabilitet (EKR) med vern mot null-divisjon.
    2. Systemet skal tilby konto-drilldown med løpende saldo fra IB til UB og en bilagsinspektør som verifiserer at $\sum \text{Debet} = \sum \text{Kredit}$ per bilagsnummer.
    3. Systemet skal beregne største kostnadsdrivere og eksakt NOK-lønnsomhetspotensial mot SMB-normer deterministisk før nøkkeltallene inngår i rapportgrunnlaget.
  * **Status:** Implementert

---

#### Epic 8: Flersides Brukergrensesnitt, Historikkstyring og Utvidet Styrepakke
*Mål: Organisere kontroll, finansanalyse, KI-rådgiver og historikk i 4 oversiktlige arbeidsflater, inkludere utvidede nøkkeltall i PDF og HTML, og gi brukeren full kontroll over sletting av lagret historikk.*

* **Story 8.1: Flersides navigasjon, utvidet PDF/HTML-eksport og sletting av historikk**
  * **Brukerhistorie:** Som daglig leder ønsker jeg et ryddig flersides grensesnitt der opplastet tilstand bevares sømløst på tvers av sider, der PDF- og HTML-styrepakken inkluderer soliditet, rentabilitet og deterministisk lønnsomhetspotensial, og der jeg enkelt kan slette all lagret historikk fra den lokale databasen.
  * **Kravkobling:** FR-8.1, FR-8.2, FR-8.3
  * **Testbare akseptkriterier:**
    1. Applikasjonen skal organiseres i 4 dedikerte sider (*Opplasting & Kontroll*, *Finansiell Analyse & HB*, *KI-Rådgiver & Eksport*, *Historikk & Trendanalyse*) med delt sesjonstilstand for både grønn og rød sti.
    2. Både PDF- og HTML-styrepakken skal inkludere nøkkeltall for soliditet og rentabilitet samt tabell over deterministisk lønnsomhetspotensial.
    3. **Sensitiv data (Sletting):** Brukergrensesnittet skal tilby en uttrykkelig «Slett all historikk»-knapp som tømmer den lokale SQLite-databasen fullstendig for alle lagrede analyseresultater og nøkkeltall.
  * **Status:** Implementert

---

## 5. Funksjonelle Krav (FR-tabell)

Kravene under beskriver forventet **systemoppførsel** og er inndelt etter prosjektets to leveransefaser (Fase 1: MVP og Fase 2: V2). Detaljert oversikt over automatiserte enhetstester finnes i `docs/KVALITETSSIKRING_OG_TESTING.md`.

### 5.1 Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering, Epic 1–4)

| ID | Krav | Systemoppførsel og Akseptkriterium (Testbart) | Verifisering (Testscenario) | Sensor-kriterium (1–7) | Status |
|:---|:---|:---|:---|:---:|:---|
| **FR-1.1** | **In-memory filinntak (Data i bevegelse)** | Opplastede CSV-filer (med autodeteksjon av `;`, `,`, `\t` samt nordiske tegnsett) og Excel-filer (`.xlsx`) skal alltid behandles in-memory (`io.BytesIO`) av sikkerhetshensyn uten at råfiler mellomlagres på disk, og norske tallformater (`100 000,00`) skal konverteres til numeriske desimaltall. | Automatisk test av norske semikolon- og desimalkomma-filer, tusenskilletegn og Excel-innlesing i minnet. | K2, K3, K7 | Implementert |
| **FR-1.2** | **Kolonnenormalisering og validering** | Systemet skal normalisere kolonnevarianter (`Kontonr`, `Konto ID`, `Debetbeløp`, `IB Beløp` m.fl.) til `Konto`, `Kontonavn`, `Debet`, `Kredit`, `IB` og `UB`. Systemet skal validere at kolonnene `Konto`, `IB`, `UB`, `Debet` og `Kredit` eksisterer, og avvise tomme eller ufullstendige filer med en forståelig norsk feilmelding. | Automatisk test av tomme filer, manglende påkrevde kolonner og kolonnevarianter fra norske regnskapssystemer. | K2, K3, K4 | Implementert |
| **FR-1.3** | **Balansekontroll ($\sum D = \sum K$)** | Systemet skal verifisere at $\sum \text{Debet} = \sum \text{Kredit}$ med avrundingstoleranse $\le 0,01$ NOK for både Saldobalanse og Hovedbok. Ved avvik $> 0,01$ NOK skal systemet avvise regnskapet med en tydelig balansefeilmelding og blokkere videre analyse i brukergrensesnittet. | Automatisk test av balanserte og ubalanserte regnskapsfiler samt referansedata i `data/sample/`. | K2, K3, K4 | Implementert |
| **FR-2.1** | **Kryssavstemming ($\text{IB} + \Delta \text{HB} = \text{UB}$)** | Systemet skal beregne netto hovedboksbevegelse ($\sum \text{Debet} - \sum \text{Kredit}$) per konto og kontrollere at inngående balanse pluss netto bevegelse er lik utgående balanse på tvers av samtlige kontoer i både Saldobalanse og Hovedbok. | Automatisk test av fullstendig avstemming, kontoer som kun finnes i Hovedbok, og kontoer i Saldobalanse uten bevegelse. | K2, K3 | Implementert |
| **FR-2.2** | **Avviksrapportering per konto** | Ved differanse $> 0,01$ NOK mellom beregnet og faktisk utgående balanse skal systemet markere regnskapet som ikke avstemt, oppgi antall avvikende kontoer og fremstille en avviksoversikt med kontonummer, kontonavn, inngående balanse, netto hovedboksbevegelse, beregnet utgående balanse, faktisk utgående balanse og avviksbeløp. | Automatisk test av avviksdeteksjon med kontroll av eksakt avviksbeløp på enkeltkontoer. | K2, K3, K4 | Implementert |
| **FR-2.3** | **NS 4102 Kontoplanmapping** | Systemet skal klassifisere 4-sifrede norske kontonumre deterministisk til `1xxx` Eiendeler, `2xxx` Egenkapital og Gjeld, `3xxx` Salgs- og Driftsinntekt, `4xxx–7xxx` Driftskostnader og `8xxx` Finans og Skatt. | Automatisk test av kontoklassifisering for alle kontoklasser og ukjente kontonumre. | K2, K3 | Implementert |
| **FR-2.4** | **Deterministisk nøkkeltallsmotor** | Systemet skal beregne driftsinntekter, varekostnad, bruttofortjeneste, bruttomargin, lønnskostnad, andre driftskostnader, driftsresultat (EBIT), driftsmargin, ordinært resultat, arbeidskapital og likviditetsgrad 1 deterministisk etter faste regnskapsformler uten bruk av språkmodell. | Automatisk test av nøkkeltallsberegning mot kjent fasit i referansedatasettet. | K1, K2, K3 | Implementert |
| **FR-3.1** | **AI Firewall Payload-begrensning og anonymisering** | Til OpenAI skal det kun sendes aggregerte nøkkeltall og prosentvise avvik. Selskapsnavn, organisasjonsnummer, kontonavn, råtransaksjoner og personopplysninger skal strippes før payload sendes til LLM. | Automatisk kontroll av at utgående KI-kontekst aldri inneholder råtransaksjoner eller identifiserende selskapsdata. | K1, K3, K5 | Implementert |
| **FR-3.2** | **Strukturert LLM-utdata (Pydantic)** | Systemet skal alltid validere KI-utdata mot det faste skjemaet `ManagementCommentary` og ettervalidere at generert tekst ikke motsier den deterministiske avstemmingsstatusen. | Automatisk test av skjemakonsistens, live API-flyt og avvisning av selvmotsigende KI-svar. | K1, K2, K3, K5 | Implementert |
| **FR-3.3** | **Frakoblet Sensormodus (Mock KI)** | Når frakoblet testmodus er aktivert (standard i brukergrensesnittet), skal systemet levere et deterministisk `ManagementCommentary`-ledelsesnotat lokalt uten API-nøkkel, tilpasset hvorvidt regnskapet er avstemt eller inneholder avvik. | Automatisk test av frakoblet rapportgenerering for både balansert regnskap og regnskap med avvik. | K2, K3, K6 | Implementert |
| **FR-3.4** | **Feilhåndtering & Nedetid** | Dersom API-kallet til OpenAI feiler (timeout, 500-error, ugyldig JSON) eller valideringen mot The AI Firewall mislykkes, skal applikasjonen ikke krasje. I stedet skal systemet automatisk falle tilbake til en deterministisk mock-rapport med en tydelig UI-advarsel om at 'KI-tjenesten er midlertidig utilgjengelig'. | Automatisk test av API-feil (timeout, 500-error, ugyldig JSON) og mislykket AI Firewall-validering med kontroll av automatisk tilbakefall til mock-rapport og UI-advarsel. | K1, K2, K3, K4, K5 | Implementert |
| **FR-3.5** | **Sikring mot hallusinering** | Systemet skal verifisere (regex/parsing) at ethvert pengebeløp som nevnes i KI-generert tekst eksakt matcher de deterministiske beløpene i Metrics-payloaden. Ved feil skal teksten forkastes. | Automatisk test av regex/parsing-verifisering der hallusinerte eller avvikende pengebeløp i KI-tekst forkastes og utløser tilbakefall til deterministisk mock-rapport. | K1, K2, K3, K5 | Implementert |
| **FR-4.1** | **In-memory PDF-generering** | Systemet skal generere en formatert PDF-rapport med tittel, revisjonsstatus, nøkkeltall, ledelsesnotat, faresignaler og tiltakstabell in-memory (`io.BytesIO`) uten å lagre rapportfilen på disk. | Automatisk test av gyldig PDF-generering i minnet, store tall og norske spesialtegn (`ÆØÅ`). | K2, K3, K4 | Implementert |
| **FR-4.2** | **PDF-nedlasting i UI** | Brukergrensesnittet skal tilby direkte nedlasting av den genererte PDF-rapporten med filnavnet `Styrepakke_Ledelsesrapport.pdf`. | Automatisk verifisering av PDF-strøm kombinert med UI-kontroll av nedlastingsknapp. | K2, K4 | Implementert |

### 5.2 Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress, Epic 5–8)

| ID | Krav | Systemoppførsel og Akseptkriterium (Testbart) | Verifisering (Testscenario) | Sensor-kriterium (1–7) | Status |
|:---|:---|:---|:---|:---:|:---|
| **FR-5.1** | **Selvstendig in-memory HTML-rapport** | Systemet skal generere én selvstendig HTML5-rapport (UTF-8) in-memory (`io.BytesIO`) med innebygd stilark, uten eksterne CSS/JS/font-lenker og uten diskskriving. | Automatisk test av gyldig, selvforsynt HTML5-dokument i minnet uten eksterne lenker. | K1, K2, K5, K7 | Implementert |
| **FR-5.2** | **Deterministisk tallkonsistens i HTML** | HTML-rapporten skal benytte nøyaktig samme ledelsesnotat (`ManagementCommentary`), ferdig utregnede nøkkeltall og avstemmingsresultat som PDF-rapporten, uten beregning i HTML/JS/LLM og uten eksponering av rå transaksjonslinjer. | Automatisk test av at nøkkeltall i HTML samsvarer med fasit og at råtransaksjoner aldri eksponeres. | K1, K2, K3, K5 | Implementert |
| **FR-5.3** | **Avstemmingsstatus og avvikstabell i HTML** | HTML-rapporten skal vise grønn godkjent-boks og tydelig tomtilstand når regnskapet er avstemt, og rød varselboks samt fullstendig avvikstabell per konto når kryssavstemmingen viser avvik. | Automatisk test av både grønn tomtilstand og rød avvikstabell i HTML-rapporten. | K2, K3, K4 | Implementert |
| **FR-5.4** | **Tilgjengelighet og responsivitet i HTML** | HTML-rapporten skal bruke semantiske HTML5-elementer, norsk språkmarkering, WCAG AA-kontrast ($\ge 4,5:1$), responsiv visning for smale skjermer og tilpasset utskriftsvisning. | Automatisk kontroll av semantisk struktur, stilark og språkattributt. | K4, K5 | Implementert |
| **FR-5.5** | **HTML-nedlasting i UI** | Brukergrensesnittet skal vise en nedlastingsknapp for HTML-styrepakken ved siden av PDF-knappen som leverer filen `Styrepakke_Ledelsesrapport.html`. | Automatisk verifisering av HTML-eksport kombinert med UI-kontroll. | K2, K4 | Implementert |
| **FR-5.6** | **XSS-sikring og norske spesialtegn i HTML** | All dynamisk tekst i HTML-rapporten skal renses mot kodeinjeksjon (XSS) via HTML-escaping før innsetting, og norske spesialtegn (`ÆØÅ`) skal gjengis uten tegnsettfeil. | Automatisk test av spesialtegn og beskyttelse mot skriptinjeksjon i HTML. | K3, K5 | Implementert |
| **FR-6.1** | **Lokal SQLite-lagring av aggregerte analyseresultater (Data i hvile)** | Kun verifiserte, aggregerte analyseresultater og nøkkeltall skal lagres lokalt i SQLite (`data/g56_accounting.db`) for historikk- og trendanalyse, med automatisk SHA-256-deduplikasjon av identiske kjøringer. | Automatisk test av lokal SQLite-lagring, SHA-256-deduplikasjon og gjenhenting av historikk. | K2, K3, K5, K6 | Implementert |
| **FR-6.2** | **Løpende saldo og relasjonell kaskadesletting** | Systemet skal støtte beregning av løpende saldo fra IB til UB og sikre at sletting av en analyse fjerner alle tilhørende poster i databasen fullstendig via relasjonell kaskadesletting. | Automatisk test av løpende saldoberegning og fullstendig kaskadesletting i databasen. | K2, K3, K5 | Implementert |
| **FR-7.1** | **CFO-nøkkeltall (Soliditet, LG2, TKR, EKR)** | Systemet skal normalisere kreditsaldoer i NS 4102 klasse 2 og beregne mellombalanse-egenkapital, Likviditetsgrad 2, Egenkapitalandel, Gjeldsgrad, TKR og EKR med vern mot null-divisjon. | Automatisk test av fortegnsnormalisering, utvidede CFO-nøkkeltall og håndtering av null-saldoer. | K1, K2, K3 | Implementert |
| **FR-7.2** | **Hovedbok-drilldown og bilagsinspektør** | Systemet skal tilby konto-drilldown med løpende saldo mot utgående balanse og debet/kredit-kontroll per bilagsnummer, samt bevare både kontonavn og bilagsbeskrivelse ved filinntak. | Automatisk test av konto-drilldown, bilagsbalanse per bilagsnummer og bevaring av beskrivelseskolonne. | K2, K3, K4 | Implementert |
| **FR-7.3** | **Deterministisk lønnsomhetsmotor** | Systemet skal beregne kostnadsdrivere og eksakt NOK-potensial mot SMB-normer deterministisk før nøkkeltallene inngår i rapportgrunnlaget. | Automatisk test av kostnadsdriveranalyse og regelbaserte lønnsomhetsanbefalinger i NOK. | K1, K2, K3, K5 | Implementert |
| **FR-8.1** | **Flersides brukergrensesnitt** | Applikasjonen skal organiseres i 4 dedikerte sider med delt sesjonstilstand og full ende-til-ende-flyt for både grønn og rød sti. | Automatisk integrasjonstest av alle 4 arbeidsflater samt ende-til-ende-kjøring av grønn og rød sti. | K4, K5, K6 | Implementert |
| **FR-8.2** | **Utvidet PDF- og HTML-styrepakke** | Både PDF- og HTML-styrepakken skal inkludere soliditets- og rentabilitetsnøkkeltall samt tabell over deterministisk lønnsomhetspotensial. | Automatisk test av at utvidede CFO-nøkkeltall og lønnsomhetspotensial vises i både PDF og HTML. | K2, K3, K4, K5 | Implementert |
| **FR-8.3** | **Sletting av sensitiv historikk («Slett all historikk»)** | Brukeren skal ha en uttrykkelig «Slett all historikk»-knapp i brukergrensesnittet som ved aktivering tømmer den lokale SQLite-databasen fullstendig for alle lagrede analyseresultater og nøkkeltall. | Automatisk test av fullstendig sletting av lagrede analyser i SQLite-databasen. | K4, K5, K6 | Implementert |

---

## 6. Ikke-funksjonelle Krav (NFR)

| ID | Kategori | Spesifikasjon | Verifikasjon |
|:---|:---|:---|:---|
| **NFR-1.1** | **The AI Firewall** | Språkmodellen (`gpt-4o-mini`) skal **aldri** utføre addisjon, subtraksjon, marginberegning eller avstemming. Alle tall skal beregnes deterministisk av systemet før de sendes som skrivebeskyttet kontekst, tekstresponsen skal alltid valideres via Pydantic-skjemaet `ManagementCommentary`, og ethvert pengebeløp i teksten skal verifiseres (regex/parsing) mot Metrics-payloaden (jf. FR-3.5). Ved API-feil eller valideringsbrudd skal systemet automatisk falle tilbake til deterministisk mock-rapport med UI-advarsel (jf. FR-3.4). | Automatisk inngangs- og utgangskontroll av KI-kontekst, skjemavalidering, regex-beløpskontroll og nedetids-fallback. |
| **NFR-1.2** | **Frakoblet Sensormodus** | Applikasjonen skal fungere 100 % lokalt og offline uten OpenAI API-nøkkel, ekstern database, Docker eller betalte skytjenester når «Bruk testmodus (Mock KI)» er aktivert. | Standardvalg i brukergrensesnittet og automatisert test av frakoblet modus. |
| **NFR-1.3** | **LLM-modell, Kostnad og API-begrensning** | Systemet skal benytte språkmodellen OpenAI `gpt-4o-mini`. Systemet skal gjøre **maksimalt 1 API-kall per kjørbar rapport/avstemming** (ingen automatiske retry-løkker eller flertrinns agent-kall per kjøring) for å holde kostnaden **under 0,10 NOK per kjøring**. Ved feil i dette ene API-kallet eller i ettervalideringen skal systemet umiddelbart falle tilbake til den deterministiske mock-rapporten uten nye API-kall (jf. FR-3.4). | Kontroll av modellkonfigurasjon (`gpt-4o-mini`), begrensning til maks 1 API-kall per rapportkjøring og umiddelbar fallback ved feil. |
| **NFR-2.1** | **Ytelse (< 5 sekunder)** | Lokal innlesing, balansekontroll, kryssavstemming, nøkkeltallsberegning, mock-KI og generering av både PDF og HTML for datasett opp til 5 000 rader skal fullføres på under 5 sekunder. | Vektoriserte tabelloperasjoner og in-memory rapportgenerering. |
| **NFR-3.1** | **Datahåndtering (Data i bevegelse vs. Data i hvile)** | **Data i bevegelse:** Opplastede CSV/Excel-filer (`.csv`, `.xlsx`) og genererte rapportfiler (`.pdf`, `.html`) skal alltid behandles in-memory (`io.BytesIO`) av sikkerhetshensyn uten at råfiler mellomlagres på disk. **Data i hvile:** Kun verifiserte, aggregerte analyseresultater og nøkkeltall skal lagres lokalt i SQLite (`data/g56_accounting.db`, ekskludert i `.gitignore`) for historikk/trendanalyse, og brukeren skal kunne tømme databasen via «Slett all historikk» (jf. FR-8.3). | Kontroll av minnebasert filbehandling, `.gitignore`-regler og automatiske databasetester. |
| **NFR-3.2** | **Personvern og LLM Payload** | Til OpenAI sendes kun aggregerte nøkkeltall og prosentvise avvik. Selskapsnavn, organisasjonsnummer, kontonavn og personopplysninger skal strippes før payload sendes til LLM. Ingen API-nøkler eller hemmeligheter skal lagres i kildekode eller git-historikk (`.env` skal ignoreres i `.gitignore`). | Automatisk verifikasjon av anonymisert KI-payload og miljøsikkerhet ved oppstart. |
| **NFR-4.1** | **Universell utforming (WCAG)** | Både brukergrensesnitt, PDF og HTML-styrepakke skal benytte semantiske statusfarger (grønn `#16a34a` ved godkjent, rød `#b91c1c` ved avvik, mørk blå `#1e3a8a` for struktur) kombinert med tekstlig statusetikett og kontrastforhold $\ge 4,5:1$. | Gjennomgang mot `docs/03_ux/UX_DESIGN_OG_WIREFRAMES.md`. |
| **NFR-5.1** | **Norske regnskapsstandarder** | Systemet skal støtte semikolon (`;`) og komma (`,`) som feltskilletegn, mellomrom/punktum som tusenskilletegn og komma som desimaltegn (`100 000,00`), samt deterministisk mapping mot NS 4102. | Automatisk test av norske tall- og filformater samt NS 4102-klassifisering. |
| **NFR-6.1** | **Plattform og kjøremiljø** | Applikasjonen skal kjøre på Python 3.10–3.11 på Windows, macOS og Linux via standard pakkeinstallasjon (`requirements.txt`), uten eksterne C-avhengigheter for HTML-eksporten. | Kontinuerlig integrasjon (`.github/workflows/ci.yml`) og `requirements.txt`. |

---

## 7. Sporbarhetsmatrise (Fase $\rightarrow$ Epic / Story $\rightarrow$ FR $\rightarrow$ NFR $\rightarrow$ Sensor-kriterium)

Denne matrisen dokumenterer kravsporbarhet fra leveransefase og brukerhistorie til funksjonelle krav, ikke-funksjonelle krav og vurderingskriterier i sensorveiledningen. Teknisk modularkitektur er dokumentert i `docs/04_architecture/ARCHITECTURE.md`, og koblingen mot de 43 automatiserte enhetstestene i `pytest` er dokumentert i `docs/KVALITETSSIKRING_OG_TESTING.md`.

| Leveransefase | Epic / Story | Funksjonelle Krav (FR) | Ikke-funksjonelle Krav (NFR) | Suksesskriterium (Seksjon 2.3) | Sensor-kriterium | Status |
|:---|:---|:---|:---|:---|:---:|:---|
| **Fase 1 (MVP)** | **Epic 1 / Story 1.1** | FR-1.1, FR-1.2 | NFR-3.1, NFR-5.1 | Pkt. 1, Pkt. 9 | K2, K3, K4, K7 | Implementert |
| **Fase 1 (MVP)** | **Epic 1 / Story 1.2** | FR-1.3 | NFR-2.1, NFR-4.1 | Pkt. 1 | K2, K3, K4 | Implementert |
| **Fase 1 (MVP)** | **Epic 2 / Story 2.1** | FR-2.1, FR-2.2 | NFR-2.1, NFR-4.1 | Pkt. 2 | K2, K3, K4 | Implementert |
| **Fase 1 (MVP)** | **Epic 2 / Story 2.2** | FR-2.3, FR-2.4 | NFR-1.1, NFR-5.1 | Pkt. 3, Pkt. 4 | K1, K2, K3 | Implementert |
| **Fase 1 (MVP)** | **Epic 3 / Story 3.1** | FR-3.1, FR-3.2 | NFR-1.1, NFR-1.3, NFR-3.2 | Pkt. 6 | K1, K2, K3, K5 | Implementert |
| **Fase 1 (MVP)** | **Epic 3 / Story 3.2** | FR-3.3 | NFR-1.2, NFR-2.1 | Pkt. 7, Pkt. 9 | K2, K3, K6 | Implementert |
| **Fase 1 (MVP)** | **Epic 3 / Story 3.3** | FR-3.4, FR-3.5 | NFR-1.1, NFR-1.3, NFR-4.1 | Pkt. 6, Pkt. 7 | K1, K2, K3, K4, K5 | Implementert |
| **Fase 1 (MVP)** | **Epic 4 / Story 4.1** | FR-4.1, FR-4.2 | NFR-3.1, NFR-4.1 | Pkt. 8, Pkt. 9 | K2, K3, K4 | Implementert |
| **Fase 2 (V2)** | **Epic 5 / Story 5.1** | FR-5.1 til FR-5.6 | NFR-3.1, NFR-4.1, NFR-6.1 | Pkt. 8, Pkt. 9 | K1, K2, K3, K4, K5, K7 | Implementert |
| **Fase 2 (V2)** | **Epic 6 / Story 6.1** | FR-6.1, FR-6.2 | NFR-3.1 | Pkt. 5 | K2, K3, K5, K6 | Implementert |
| **Fase 2 (V2)** | **Epic 7 / Story 7.1** | FR-7.1, FR-7.2, FR-7.3 | NFR-1.1, NFR-2.1 | Pkt. 4, Pkt. 5 | K1, K2, K3, K4, K5 | Implementert |
| **Fase 2 (V2)** | **Epic 8 / Story 8.1** | FR-8.1, FR-8.2, FR-8.3 | NFR-3.1, NFR-4.1 | Pkt. 5, Pkt. 8 | K2, K3, K4, K5, K6 | Implementert |

---

## 8. Beslutningslogg og Lukkede Dokumentasjonshull (K5–K7)

Følgende punkter ble identifisert under revisjonene til v1.1, v2.1, v2.2 og v2.3 og er nå **ferdig lukket og verifisert**:

1. **Konsistent testantall på tvers av dokumentasjonen (K3 / K6) — LUKKET OG OPPDATERT (v2.0):**
   * Testsuiten har **43** beståtte automatiserte tester fordelt på 6 testfiler, dokumentert i detalj i `docs/KVALITETSSIKRING_OG_TESTING.md`.
   * Testantallet (**43**) er synkronisert i `README.md`, `PRD.md` og `docs/KVALITETSSIKRING_OG_TESTING.md`.
2. **Synkronisering av arkitektur- og UX-dokumentasjon etter Epic 5 (K1 / K4 / K5) — LUKKET:**
   * Mappestrukturen og dataflytdiagrammet i `docs/04_architecture/ARCHITECTURE.md`, wireframes i `docs/03_ux/UX_DESIGN_OG_WIREFRAMES.md`, testtabellen i `docs/KVALITETSSIKRING_OG_TESTING.md` og filoversikten i `README.md` er oppdatert slik at planleggingsdokumentene samsvarer 100 % med levert løsning.
3. **Clone-URL i README (K6) — VERIFISERT:**
   * `README.md` peker direkte til kurs-repositoriet `https://github.com/IBE160-2026/G56-guimaraes.git`.
4. **Skille mellom faglærers rammeverksfiler og studentens utviklingsverktøy (K1 / K7) — FASTSATT:**
   * Sesjonslogg-ferdigheten er konsolidert inn i `.agents/skills/sesjonslogg/SKILL.md` og forankret i `AGENTS.md` og `GEMINI.md`. Utviklingsverktøyet i prosjektet G56 er utelukkende **Google Gemini Antigravity**.
5. **Avklaring av datahåndteringspolicy: Data i bevegelse vs. Data i hvile og LLM-personvern (Tilbakemelding pkt. 4.2) — LUKKET (v2.1):**
   * **Data i bevegelse:** Opplastede CSV/Excel-filer og genererte PDF/HTML-rapporter behandles alltid in-memory (`io.BytesIO`) av sikkerhetshensyn uten diskskriving av råfiler (Story 1.1, FR-1.1, NFR-3.1).
   * **Data i hvile:** Kun verifiserte, aggregerte analyseresultater og nøkkeltall lagres lokalt i SQLite for historikk- og trendanalyse (Seksjon 3.2, Story 6.1, FR-6.1, NFR-3.1).
   * **Sensitiv data (Sletting):** Lagt til funksjonskrav **FR-8.3** om at brukeren skal ha en «Slett all historikk»-knapp som tømmer SQLite-databasen.
   * **LLM Payload og personvern:** Presisert i **NFR-3.2** og **FR-3.1** at kun aggregerte nøkkeltall og prosentvise avvik sendes til OpenAI, og at selskapsnavn, organisasjonsnummer, kontonavn og personopplysninger skal strippes før payload sendes til LLM.
6. **Faseinndeling av Epics (MVP vs. V2) og fjerning av kodenavn fra kravspesifikasjonen (Tilbakemelding pkt. 4.1) — LUKKET (v2.2):**
   * Definert en tydelig scope-inndeling i Seksjon 3, 4 og 5 der **Epic 1–4** er gruppert under **Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)** og **Epic 5–8** er gruppert under **Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress)**.
   * Fjernet alle referanser til spesifikke Python-funksjoner, variabelnavn og tekniske API-signaturer fra brukerhistorier og funksjonelle krav, og erstattet dem med normativ systemoppførsel.
7. **Feilhåndtering i The AI Firewall, sikring mot beløpshallusinering og LLM-kostnadsstyring (Tilbakemelding pkt. 4.3) — LUKKET (v2.3):**
   * **Feilhåndtering & Nedetid (FR-3.4):** Spesifisert i Epic 3 (Story 3.3) og FR-tabellen at dersom API-kallet til OpenAI feiler (timeout, 500-error, ugyldig JSON) eller valideringen mot *The AI Firewall* mislykkes, skal applikasjonen ikke krasje, men automatisk falle tilbake til en deterministisk mock-rapport med en tydelig UI-advarsel om at `'KI-tjenesten er midlertidig utilgjengelig'`.
   * **Sikring mot hallusinering (FR-3.5):** Spesifisert i Epic 3 (Story 3.3) og FR-tabellen at systemet skal verifisere (regex/parsing) at ethvert pengebeløp som nevnes i KI-generert tekst eksakt matcher de deterministiske beløpene i Metrics-payloaden, og at teksten skal forkastes ved feil.
   * **LLM-modell, kostnad og API-begrensning (NFR-1.1 / NFR-1.3):** Definert i NFR at modellen som brukes er OpenAI `gpt-4o-mini`, og at systemet skal gjøre maksimalt 1 API-kall per kjørbar rapport/avstemming for å holde kostnaden under 0,10 NOK per kjøring.

---

## 9. Endringslogg

| Versjon | Dato | Forfatter | Beskrivelse av endring |
|:---|:---|:---|:---|
| **v1.0** | 2026-10-15 | Victor Guimaraes (G56) | Første utgave av PRD basert på revidert `product-brief.md` (Epic 1–4: Filinntak, Balanse- og kryssavstemming, KI-rapport med Mock-modus og PDF-eksport). |
| **v1.1** | 2026-11-02 | Victor Guimaraes (G56) / `bmad-agent-pm` | **Godkjent v1.1 — Lagt til Epic 5 (FR-5.1 til FR-5.6): Presentasjonsklar HTML-styrepakke.** Etablert krav til selvstendig HTML-rapport i minnet, XSS-sikring og full tallkonsistens med PDF-rapporten. |
| **v2.0** | 2026-11-07 | Victor Guimaraes (G56) / `bmad-agent-architect` | **Godkjent v2.0 — Strategisk Finansanalyse, Hovedbok-Drilldown og SQLite-Historikk (Epic 6–8):** (1) Innført lokal SQLite-historikk (`data/g56_accounting.db`) med SHA-256-deduplikasjon og kaskadesletting. (2) Utvidet deterministisk CFO KPI-pakke med fortegnsnormalisering, mellombalanse-egenkapital, Likviditetsgrad 2, Lønnsandel, Egenkapitalandel, Gjeldsgrad, TKR og EKR. (3) Konto-drilldown, bilagsinspektør og regelbasert lønnsomhetsmotor uten slidere. (4) Omstrukturert UI til 4 sider og utvidet PDF/HTML-styrepakke samt testsuiten til 43 tester. |
| **v2.1** | 2026-11-12 | Victor Guimaraes (G56) / `bmad-agent-pm` | **Godkjent v2.1 — Presisert Datahåndteringspolicy og Personvern (Tilbakemelding pkt. 4.2):** Eliminert selvmotsigelse mellom Story 1.1/NFR-3.1 og seksjon 3.2 ved å skille tydelig mellom *Data i bevegelse* (in-memory via `io.BytesIO`) og *Data i hvile* (kun verifiserte, aggregerte analyseresultater og nøkkeltall i lokal SQLite). Lagt til **FR-8.3** («Slett all historikk»-knapp som tømmer SQLite-databasen), oppdatert **NFR-3.2** med krav til anonymisering av LLM-payload, og omskrevet kravene til normativt språk. |
| **v2.2** | 2026-11-12 | Victor Guimaraes (G56) / `bmad-agent-pm` | **Godkjent v2.2 — Scope-strukturering (Fase 1 MVP vs. Fase 2 V2) og fjerning av kodenavn (Tilbakemelding pkt. 4.1):** Lagt inn definisjon av Scope-inndelingen før Epic 1, gruppert Epic 1–4 under *Fase 1: Kjerneflyt & The AI Firewall (MVP - Obligatorisk for lansering)* og Epic 5–8 under *Fase 2: Analytiske utvidelser (V2 - Kan kuttes ved tidspress)*. Fjernet referanser til spesifikke Python-funksjoner og tekniske variabelnavn fra kravtabeller og brukerhistorier til fordel for ren systemoppførsel. |
| **v2.3** | 2026-11-12 | Victor Guimaraes (G56) / `bmad-agent-pm` | **Godkjent v2.3 — Feilhåndtering i The AI Firewall, Hallusineringssikring og LLM-kostnadsstyring (Tilbakemelding pkt. 4.3):** Lagt til **FR-3.4** (Feilhåndtering & Nedetid: automatisk fallback til deterministisk mock-rapport med UI-advarsel `'KI-tjenesten er midlertidig utilgjengelig'` ved API-feil eller brudd på *The AI Firewall*) og **FR-3.5** (Sikring mot hallusinering: regex/parsing-verifisering av alle pengebeløp i KI-tekst mot deterministisk Metrics-payload med forkasting ved avvik) under Epic 3 (inkl. Story 3.3). Oppdatert ikke-funksjonelle krav (**NFR-1.1** og **NFR-1.3**) med modellvalg (`gpt-4o-mini`), maksimalt 1 API-kall per kjørbar rapport/avstemming og kostnadstak på under 0,10 NOK per kjøring. |
