# Whitepaper quality framework

A scorecard for judging any whitepaper - one you generated, one a client sent, or a competitor's.

## What this is, and what it isn't

**No validated, universal whitepaper scoring rubric exists.** A 48-search review of published frameworks (Nov 2026) found only: two university course rubrics, three awards-programme criteria, one vendor content guide, and performance-scoring models that measure traffic rather than quality. None has published empirical validation. Several widely cited tools (CRAAP, SIFT, Toulmin) publish no numerical scale at all.

So this framework is **synthesized**, not adopted. Every criterion traces to a named published source, listed at the end. The weights and thresholds are reasoned conventions, not measured ones - say so if a client asks.

**Three scores, never averaged together.** Editorial quality, legal compliance, and market performance are different dimensions measuring different things. A compliance failure cannot be offset by good prose, and download numbers say nothing about whether the argument holds.

- **Part A - Quality score** (0-100, pre-publication, on the document itself)
- **Part B - Compliance gate** (pass/fail, pre-publication, where applicable)
- **Part C - Performance** (measured after publication, not scored)

---

# Part A: Quality score

Score each dimension 0-4 against the anchors, then weight. Anchors follow the Weave Content Evaluation Guide (2025) error-rate scale:

| Score | Anchor |
|---|---|
| **4** | Fully met. No issues found. |
| **3** | Substantially met. Minor issues in under ~10% of the relevant material. |
| **2** | Partially met. Issues in ~10-25%. Needs work before publication. |
| **1** | Largely unmet. Issues in over ~25%. |
| **0** | Absent, or actively misleading. |

**Dimension points = (score ÷ 4) × weight.**

| # | Dimension | Weight |
|---|---|---|
| 1 | Argument and thesis | 20 |
| 2 | Evidence and sourcing | 20 |
| 3 | Methodology transparency | 10 |
| 4 | Reader fit | 10 |
| 5 | Structure and findability | 10 |
| 6 | Clarity and readability | 10 |
| 7 | Decision usability | 10 |
| 8 | Independence from the pitch | 10 |
| | **Total** | **100** |

## 1. Argument and thesis — 20

Assessed with the Toulmin model (claim, grounds, warrant, backing, qualifier, rebuttal):

- One identifiable thesis the paper exists to prove.
- **Claim** stated explicitly, not implied.
- **Grounds** - evidence actually presented for it.
- **Warrant** - the bridge from evidence to claim is made, not assumed. This is the most commonly missing element.
- **Qualifier** - the claim's limits are stated rather than overclaimed.
- **Rebuttal** - the strongest counter-argument is engaged, not strawmanned.
- Each section advances the argument; none is filler.

Score 0 if the paper has no argument, only a topic.

## 2. Evidence and sourcing — 20

- Every significant claim carries a stat, study, named example or logical proof.
- Sources are **named, dated and traceable** to the original, not to an article quoting it (SIFT, "Trace claims back to the original context").
- Sources pass CRAAP: Currency, Relevance, Authority, Accuracy, Purpose.
- **Primary research present**, or its absence acknowledged. A paper assembled from statistics everyone already quotes scores 2 at most.
- No figure cited second-hand through an aggregator.
- Uncertain findings are reported as uncertain (GRADE: High / Moderate / Low / Very low certainty - never present Low as established).
- Limitations stated: sample, scope, what the data cannot show.
- Charts built only from complete underlying numbers.

Score 0 if any load-bearing claim is unsourced.

## 3. Methodology transparency — 10

Notable: in the only published academic whitepaper rubric with weights (Southern Illinois University Edwardsville, MC 451), **Methods carries the heaviest weighting of any criterion** — 60 of 250 points. Methodology is not a formality.

- How the data was gathered or conclusions reached is explained.
- Sample, period, instrument and exclusions stated.
- A reader could in principle reproduce or challenge it.
- Where third-party studies carry the argument, their quality is appraised, not just cited (AMSTAR 2 for systematic reviews; CASP for trials).
- Sponsorship and conflicts of interest disclosed.

**If the paper is not research-based, mark this N/A** and exclude its 10 points from the denominator, rescaling the total to 100. This conditional-denominator method is taken from the CDC Clear Communication Index. Do not score a backgrounder down for having no methodology — but do not let an opinion piece claim research authority either.

## 4. Reader fit — 10

- One named role the paper is written to (ISO 24495-1 Principle 1: readers get what they need).
- Depth matched to that reader's sophistication — no over-explaining to experts, no under-explaining to generalists.
- Jargon defined on first use, or avoided.
- **Forwarding test:** an executive, a technical evaluator, finance and procurement each find something usable. In B2B the asset has to travel to close.
- The buying stage matches the paper type (a product backgrounder aimed at cold prospects scores 1).

## 5. Structure and findability — 10

ISO 24495-1 Principle 2 (findable), plus the Delaware rubric's organisation and coherence criteria:

- Executive summary stands alone: problem, key findings, recommendation, in 100-200 words.
- The main finding is in the summary, not withheld for page nine.
- Headings describe content and survive skim-reading.
- Sections are self-contained, because readers arrive mid-document and forward single pages.
- Callout stats, pull quotes, page numbers; a glossary where the audience needs one.
- No layout-dependent prose ("the table on the left").

## 6. Clarity and readability — 10

- Sentences mostly under 25 words; paragraphs no more than 5 sentences (GOV.UK clear-language guidelines).
- Active voice predominant (GOV.UK; Plain Writing Act 2010: clear, concise, well-organized).
- Readers can understand what they find (ISO 24495-1 Principle 3).
- Rigour sits in the evidence, not the register. Jargon-armoured prose scores low even when technically accurate.

**Readability targets.** Sourced figures: Flesch Reading Ease 60-70 and Flesch-Kincaid grade 7-8 are Microsoft's *general* recommendation for most documents; Gunning Fog 7-8 is suggested by secondary commentary (ACM, 2022); the UK Home Office recommends a maximum reading age of 9 for public-service content; the CDC targets ≥90 on its Clear Communication Index.

**None of these is a B2B whitepaper standard,** and a specialist paper will score worse on formulas purely because its terminology is polysyllabic. Working judgment: hold the **executive summary** to roughly Flesch-Kincaid grade 8-10, and let the technical body sit higher. Formula scores are a diagnostic for unreadable prose, never a target to optimise — no formula can tell whether a specialist audience actually understood the argument.

## 7. Decision usability — 10

ISO 24495-1 Principle 4 (usable), plus the CDC Index's "Main Message and Call to Action":

- The reader can act on it. Recommendations are specific, not "consider adopting a strategic approach".
- **One reusable buyer tool** — checklist, framework, comparison table, maturity model, calculator, worksheet — self-contained enough to survive being screenshotted out of the document.
- Evaluation criteria the reader can take into an internal meeting.
- A clear next step matched to the reader's stage.

## 8. Independence from the pitch — 10

Gartner's public research summary on message quality notes that strong B2B messaging addresses **audience objectives rather than feature-and-function focus**. FINRA Rule 2210 requires communications to be "fair and balanced". Both point the same way.

- **The so-what test:** strip out the company name and product. Is there still an insight the reader didn't have? If not, score 0 — it's a brochure.
- The method is explained before any product appears.
- Company and product material sits at the back, not in the body.
- Alternatives are represented accurately, including their genuine strengths.
- Risks named are real — the test is whether the risk would still exist if you sold nothing. Manufactured urgency scores 0.
- No superlatives without proof.

## Floor rules

Borrowed from the ECDMA awards method (winner needs ≥80/100 **and** ≥8/10 on the primary criterion), which prevents a strong average from hiding a fatal weakness:

- **No dimension may score below 2.** One dimension at 1 caps the paper at "major rework" regardless of total.
- **Argument and Evidence must each score ≥3.** These are the paper's reason to exist.
- **Any 0 is a publication block**, whatever the total.

## Thresholds

Conventions, set by analogy to the CDC Index's ≥90 target and ECDMA's ≥80 award threshold. **Not empirically validated.**

| Score | Verdict |
|---|---|
| **90-100** | Publish. |
| **80-89** | Publish after the named fixes. |
| **65-79** | Significant rework; do not send to a client. |
| **50-64** | Structurally broken. Rewrite from the outline. |
| **<50** | Wrong asset, wrong argument, or no evidence. Go back to step zero. |

---

# Part B: Compliance gate

**Pass/fail per applicable item. Not scored, not averaged.** Every regulatory framework reviewed is rule-based with no numeric scale, because you cannot offset a misleading claim with good design.

### Applies to every commercial whitepaper

- **Claim-to-source log.** Every objective performance or benefit claim is listed against its evidence. The FTC's reasonable-basis standard (Policy Statement on Advertising Substantiation, 1984) is assessed claim by claim — type of claim, consequences of being wrong, and what experts in the field consider adequate. There is no fixed study count.
- **Evidence held *before* publication.** UK CAP Code rule 3.7 requires documentary evidence in hand before the claim runs, not available on request afterwards. Treat this as the hard deadline it is.
- **No material misleading** by statement, implication, omission, qualification or exaggeration (CAP 3.1, 3.9, 3.11).
- **Endorsement and sponsorship disclosure.** Paid experts, partners and study sponsors identified; results presented must be typical, not best-case (FTC Endorsement Guides, 16 CFR 255, revised July 2023).
- **Customer names and logos** used with written permission.
- **Dates on all data**, and a review date on the paper.

### Financial services

- **UK:** a whitepaper can constitute a financial promotion. Communications must be fair, clear and not misleading, with fair and prominent indication of relevant risks (FCA Handbook COBS 4.2).
- **US broker-dealers:** fair and balanced, a sound basis for evaluating the facts, no exaggerated, unwarranted or promissory claims, with required approval and recordkeeping (FINRA Rule 2210). Institutional classification does not waive truthfulness.
- **US investment advisers:** no unsubstantiated material statements of fact, no misleading implications, fair and balanced treatment of material risks and benefits, no cherry-picked performance (SEC Rule 206(4)-1, effective May 2021).

### Health, medical and life sciences

- **Competent and reliable scientific evidence**, judged on quality, quantity, relevance to the specific claim, and the totality of the evidence; health claims generally need randomised controlled human testing (FTC Health Products Compliance Guidance, 2022).
- **Fair balance** between efficacy and risk, no omission of material facts, significant limitations stated (FDA OPDP).
- **UK:** evidence for objective health claims, human trials where relevant, no absolute-safety or guaranteed-outcome claims (CAP Code section 12).

### Sign-off

Legal, compliance and product review **before** publication, not after. Build the time into the schedule and tell the user it is needed. The frameworks above are jurisdiction-specific; confirm what applies in the relevant market.

---

# Part C: Performance

Measured after publication. **Not part of the quality score** — a bad paper can be downloaded heavily and a good one can be badly promoted.

### Measure consumption, not just capture

The standard metric — downloads — measures the landing page, not the paper. Instrument reading instead:

- **Reads** (an open with engagement, not a click), **read time**, and **average time spent** (Issuu's model: read time ÷ reads).
- **Section-level drop-off.** Where readers stop is the single most actionable number about a whitepaper, and a fixed-layout PDF cannot report it.
- **Consumption gap** — time from form fill to first open. NetLine's network measured 39 hours in 2024, up from 31 in 2023, meaning a registration is not a read and a fast sales follow-up often arrives before the prospect has read anything.

### Lead and pipeline

- Score a whitepaper download as a **weak intent signal** in lead scoring, not an MQL by itself (Adobe Marketo Engage person-scoring model: behavioural plus demographic fit, threshold agreed with sales from deal history).
- Track the funnel by cohort: form conversion → MQL → SQO/SAO → pipeline contribution → revenue contribution (LinkedIn Marketing Solutions metrics framework).
- Use multi-touch attribution (HubSpot: first/last interaction, U-shaped, W-shaped, full path) and treat the allocation as a **model assumption, not causal proof**.

### Reference figures

All platform-specific. **Not industry standards** — use them to sanity-check your own numbers, never to set a target or quote to a client:

| Figure | Source |
|---|---|
| 39 hours average request-to-open (2024, up from 31 in 2023) | NetLine, 2025 State of B2B Content |
| 60 registrations per hosted whitepaper | NetLine, 2025 (platform-specific) |
| 34% of registrants report an expected purchase decision within 12 months | NetLine, 2025 (stated intent, not realised purchase) |
| 7.2 minutes average time per content asset; 4.3 views per visitor | ON24 Content Hub, 2025 (mixed asset types) |
| 71% of whitepaper projects published as planned (214 of 300); 50 abandoned, 36 published with defects | Gordon Graham, 2022 — his own projects; an editorial outcome, not an ROI benchmark |

No validated cross-industry benchmark exists for whitepaper completion rate, MQL-to-SQL conversion, or pipeline attributable to a single gated paper. Instrumentation and funnel definitions differ too much between organisations. Build your own baseline over three or four papers and compare against yourself.

---

## Sources

Research run via Exa Agent, 3 November 2026: 48 searches, 38 published frameworks reviewed across seven areas.

**Whitepaper and content rubrics:** MC 451 White Paper Rubric (Southern Illinois University Edwardsville, 250-point, Methods weighted heaviest at 60); Assessment Rubric for White Paper (University of Delaware, A-F, 14 criteria); Weave Content Evaluation Guide (2025, 4-level anchors across accuracy, completeness, redundancy, conciseness, clarity, emphasis); Spotlight on Excellence content criteria (NRECA, 100-point); ECDMA Global Awards content criteria (2026 cycle, weighted 35/25/20/15/5 with an ≥80 plus ≥8/10 rule).

**Content quality and performance:** Content Marketing Institute content-scoring process (2024, qualitative and quantitative 1-5 scorecards); Red Hat four-subscore model via CMI (2017); SiriusDecisions/Forrester content-usage study (2019, n=316); Gartner messaging-quality public summary (pillar labels not publicly disclosed).

**Readability and plain language:** ISO 24495-1:2023 (four principles: relevant, findable, understandable, usable); Plain Writing Act 2010; GOV.UK clear-language guidelines; UK Home Office readability guidance; CDC Clear Communication Index (20 items, ≥90 target, conditional denominator); Flesch Reading Ease and Flesch-Kincaid; Gunning Fog.

**Evidence and regulatory:** FTC Advertising Substantiation Policy Statement (1984); FTC Health Products Compliance Guidance (2022); FTC Endorsement Guides, 16 CFR 255 (2023); UK CAP Code sections 3 and 12; FCA Handbook COBS 4.2; FINRA Rule 2210; SEC Rule 206(4)-1 (2021); FDA OPDP promotional-claim requirements.

**Argument and appraisal:** Toulmin model (via Purdue OWL); CRAAP test (CSU Chico); SIFT (Caulfield, 2019); GRADE certainty of evidence; AMSTAR 2 (Shea et al., 2017); CASP RCT checklist (2020).

**Google:** Search Quality Rater Guidelines page-quality scale and E-E-A-T; Creating Helpful, Reliable, People-First Content self-assessment. Both apply to a crawlable paper or its landing page; neither is a numeric factor.

**Measurement:** Issuu document statistics; NetLine 2025 State of B2B Content; ON24 Content Hub; Adobe Marketo Engage person scoring; HubSpot attribution models; LinkedIn Marketing Solutions metrics framework.

### Caveats

- No framework found publishes empirical validation. Several are explicitly not meant to be totalled — CASP and AMSTAR 2 both say so.
- No proprietary analyst-firm document-level whitepaper scorecard is public. Gartner's messaging-radar pillar names are not disclosed; the criteria above are its published findings, not its internal labels.
- The weights, floor rules and thresholds in Part A are this framework's own reasoning by analogy. They are defensible, not measured. Never present them to a client as an industry standard.
