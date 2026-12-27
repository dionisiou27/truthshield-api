# CHANGELOG

## 2026-12-27

### Whitepaper separates what is built from what is planned

#### Changed
- **Four-eyes principle** (`docs/STRATEGIC_WHITEPAPER.md`, 5.2.5). Marked as
  planned, because the code asks for one reviewer only.
- **Personal data** (section 8). "No personal user data collected" did not hold.
  Evidence snapshots keep the text and the id of a post, which is personal data
  even with a pseudonym. The section now names the safeguards instead.
- **EU data residency** (section 8). Marked as planned. Texts go to external AI
  and search services, and the code sets no EU region for them.
- **Horizon Europe proposal** (section 1). Submitted on 23 September 2026, no
  longer "preparing".
- **Roadmap** (section 11). The pre-seed round, the hardening of the prototype,
  the first live version on TikTok and everything that depends on it no longer
  carry a date. They were planned for the second half of 2026.

### Verdicts and sources say only what was checked

Fixed word rules marked true statements as misinformation, replies argued
against claims that had been rated true, and source lines named institutions
nobody had consulted.

#### Fixed
- **True statements marked as false** (`src/core/ai_engine.py`,
  `src/core/text_detection.py`, new `src/core/known_narratives.py`). Two words
  such as "real" and "fake" anywhere in a text counted as a contradiction and
  forced the verdict. Word checks no longer touch the verdict. They are listed
  in the new field `review_hints`. The fixed rules on von der Leyen and Bucha now
  tell a text that repeats the narrative from one that reports or denies it.
  When rule and analysis disagree, no verdict is issued and a person decides.
- **Counter-speech against true claims**. No reply is drafted for a claim rated
  likely true or when nothing was checked. `details.no_response_reason` says why.
  For an open verdict the prompt says "open", no longer "misleading".
- **Sources nobody consulted** (new `src/core/source_selection.py`,
  `src/ml/guardian/response_generator.py`, `docs/index.html`). Missing sources
  were filled up with names such as "EU | Reuters | bpb". The closing line is now
  written by code from the pages that were found. Homepages of institutions are
  offered as "Read more". Topics match whole words, so "geschimpft" no longer
  brings up the WHO. Accusations against politicians are searched like any claim.
- **Unknown sites passed the authority threshold** (`src/core/source_adapter.py`).
  A whitelisted name anywhere in the address was enough, so
  "example.org/who.int/x" counted as the WHO and "microsoft.com" as "ft.com".
  Sources are now classified by their domain. Everything below the threshold is
  marked as background and cannot be named in a reply.
- **Jokes about mass violence** (`src/ml/guardian/claim_router.py`,
  `src/ml/learning/bandit.py`). Denial of established atrocities is a claim type
  of its own with high risk. High risk always gets a firm tone, as the whitepaper
  says. A mention of mass violence or an open verdict rules out the witty and
  spicy tones. Both rules apply before sampling, so learning cannot undo them.
  The meme persona stays silent on such claims.

#### Changed
- `ClaimRouter.classify_claim()` returns the most serious type first. The order
  was random before.
- The International Criminal Court is on the source whitelist, because the Bucha
  rule cites it.

### Numbers say only what was measured, and a person sees what matters

Several scores were made up or never read. Lies about elections could end up in
the archive without anybody looking at them.

#### Fixed
- **Campaigns were not recognised** (`src/core/coordinated_behavior.py`). The API
  accepts 16 signals, but the detector looked for other names, so only 2 had an
  effect. A textbook campaign scored 0 of 10 and an alert was out of reach. All
  signals count now.
  One kind of sign alone, for example many likes, stays below the review limit.
  The weights are unchanged. The new limits are assumptions, not measurements.
- **Lies about elections were archived** (`src/core/kpi.py`,
  `src/api/monitoring.py`). Harmful topics are reviewed from 10,000 expected
  reach on, not only above 50,000. The same goes for items without a topic. A
  client budget no longer archives a harmful topic, and the weights of elections,
  health and safety cannot be set below the review limit. When a platform does
  not tell the views, the followers are used instead of 0. A likely campaign is
  seen while it is still small.
- **Account names in evidence files** (`src/core/evidence.py`). Names in fields,
  links and texts become keyed pseudonyms. New snapshots are deleted after 30 days
  (`EVIDENCE_RETENTION_DAYS`), their hash stays in `manifest.jsonl`. Older files
  are not touched. The folder is now ignored by git and Docker.
- **Invented detection of AI content** (`src/core/detection.py`). Texts of more
  than 60 words were called synthetic, images were never opened, and false claims
  were marked synthetic too. `is_synthetic` is empty, because no detector is
  built in.
- **Likes overruled the expert** (`src/core/ml_learning.py`,
  `src/api/ml_feedback.py`). An expert's verdict stays. Feedback for an unknown
  interaction is answered with 404 instead of "success".
- **Parallel requests could mix up their data** (`src/core/ai_engine.py`,
  `src/core/detection.py`). Search details were kept on the shared engine. They
  now travel with the result of the request.
- **Popular posts were called misleading** (`/triage/item`). Reach and a partly
  coordinated spread no longer change the suggested verdict.
- **`.gitignore`**: the rule for `STRATEGY/` was saved in another encoding and
  never worked.

#### Changed
- `astro_score`, `is_synthetic`, `engagement_score` and `confidence` are empty
  (`null`) when nothing was measured. They were 0.0, false, 0.85 and 0.3.
- `ai_response.tone_variant` tells which tone the bandit picked.
- RKI, NASA and IPCC are on the source whitelist. The code already recommended
  them, but they counted as unknown. Mimikama is linked at its current address.

#### Removed
- FactCheckEU as a suggested source. The linked site is empty.

### German is read as German, and a word alone is no threat

"Der Verein hat die Meisterschaft gewonnen" was a critical threat, because the
article "die" was read as the English "die". The other way round, "Merkel
entsorgen!" was harmless, because the German lists were never applied.

#### Fixed
- **Language** (`src/core/language.py`). Three places guessed the language with
  three different rules. There is one function now.
- **Threats and hate** (`src/ml/guardian/harm_patterns.py`). A word alone is not
  enough any more, people have to be the target. "Alle Menschen sind frei und
  gleich" was hate, "COVID vaccines kill children" was a threat. Political
  demands and criticism of politicians are no hate either.
- **Vaccine myths** are a health topic now. "Vaccines cause autism" matched
  nothing, because the lists looked for the whole word "autis".
- **No jokes when people die.** Guardian answers such claims in a firm or
  empathic tone, also when the claim is wrong.

#### Measured
On 12,076 ordinary sentences from open sources (interface texts of Django,
Wagtail and pretix, the UN Declaration of Human Rights):

| | Before | Now |
|---|---|---|
| German read as English | 1,926 of 5,926 | 38 |
| English read as German | 0 of 6,150 | 29 |
| Taken for a threat | 278 | 0 |
| Taken for hate | 17 | 0 |

#### Known limits
- Word lists do not recognise most hate. Of 30 new hateful sentences written for
  this test, 23 went unnoticed (27 before). A model would have to judge this.

### Approvals need a login

The name in an approval was a field in the request. It now comes from a personal
access token, so "human-reviewed" stands for a person who was logged in.

#### Added
- **Personal access tokens** (`src/core/access.py`, `src/api/auth.py`,
  `scripts/create_access_token.py`). Approvals, settings, watchlists and the
  learning system need a token. The server stores only its SHA-256 hash. The
  "Authorize" button on `/docs` takes the token.
- **Who did what** (`demo_data/audit_log.jsonl`). Every request that can change
  something is logged with the name of the person.

#### Changed
- **Set `ACCESS_TOKENS` on the server.** Without it the closed functions answer
  503. The demo page, the fact-check and reading the compliance information work
  as before, without a token.
- The fields `analyst` and `approved_by` in a request have no effect any more.
- Git and Docker ignore the audit log, the publish queue and the watchlists,
  because they hold names. The files are created at the start.

#### Known limits
- Everybody with a token may do everything. There are no roles yet, and the
  four-eyes principle for sensitive topics is not built.
- The audit log is a local file. A host without a permanent disk loses it with
  every restart.

## 2026-12-26

### Public repository aligned with the project's red lines

A person approves every reply, and every label states what is true at that
moment. The code, the demo and the documents now say the same.

#### Fixed
- **Demo verdict display** (`docs/index.html`). Claims rated `misinformation`,
  the strongest false verdict, were shown with a green dot and the word
  "Verified". They are now shown as false. A high rating level alone no longer
  counts as true.
- **Disclosure label** (`src/core/constraints.py`). Generated text was labelled
  "human-reviewed" before anyone had reviewed it. It now reads "draft, not yet
  reviewed". `mark_human_reviewed()` sets the reviewed label and needs a named
  reviewer.

#### Changed
- **Publish queue** (`src/core/publish.py`, `src/api/content.py`,
  `src/api/monitoring.py`). Nothing is queued without a named human reviewer,
  even when `auto_post_enabled` is set. Routing no longer queues anything.
- **Demo rating**. The page shows low, medium or high instead of a percentage,
  because the levels are assigned by rule and not measured.
- **README and whitepaper**. Founder background, advisory list, proposal status
  and the 2028 roadmap corrected.

#### Removed
- Outdated 2025 planning notes (`STRATEGY/`, except the technical roadmap) and
  old sales demos (`src/QUICK-START.md`, `scripts/demo_script.py`,
  `scripts/streamlit_app.py`, `scripts/create_strategy.ps1`). They predate the
  current red lines and described ideas the project has ruled out, such as
  automatic posting and profiling of users. Figures in the sales demos were
  placeholders, not measurements.

## 2026-06-10

### Paper-Code Alignment & Hygiene

Triggered by an internal code-paper consistency audit (June 2026) ahead of the
"Inverting the Machine" review. The code was brought up to the hard guarantees
claimed in the paper and README; paper claims were not weakened to match code.

#### Added
- **`src/core/constraints.py`** — single source of truth for immutable safety
  boundaries. `ImmutableConstraints` and `NegativeSignals` moved here and
  hardened with an immutable metaclass (class-attribute reassignment/deletion
  raises at runtime). Re-exported from `src/ml/learning/bandit.py` for
  backwards-compatible imports.
- **Source-weight integrity guard** — `verify_source_weights_integrity()`
  checks a SHA256 of `SOURCE_CLASS_WEIGHTS` against a pinned hash at app
  startup (`src/api/main.py`); CRITICAL log + startup abort on mismatch.
- **Hard authority threshold** (`source_ranker.py`) — sources below
  `MIN_SOURCE_AUTHORITY` (0.70 / REPUTABLE_MEDIA) are excluded from the citation
  pool before ranking and marked `SourceUsageType.RETRIEVAL` (still usable for
  discovery/context). Wikipedia and Unknown sources can no longer be cited.
- **Hard diversity constraints** (`source_ranker.py`) — max one source per
  domain and a minimum of two source classes per intervention. When
  unsatisfiable, `diversity_constraint_unmet` is set and surfaced through
  `GuardianResponse` into the `/prepare-guardian` API response for human review.
- **AI disclosure** — `AI_DISCLOSURE_DE/EN` + idempotent, budget-safe
  `append_ai_disclosure()`. Appended in all generation paths (`ai_engine`
  LLM + degraded fallback, `content_templates`, surfaced via
  `response_generator`).
- **Runtime reward-weight validation** (`bandit.py`) — engagement weights are
  validated against `MAX_ENGAGEMENT_WEIGHT` in `__init__` and on every
  `calculate_reward()`; violations raise instead of silently optimizing.
- **CI** — `.github/workflows/tests.yml` runs the ML pipeline tests and the
  reward-poisoning/drift test on push/PR against `main`.
- **`demo_data/legacy_brand_personas.py`** — archived B2B brand personas.
- 26 new ML-pipeline unit tests covering the above.

#### Changed
- README: status corrected to TRL 4 (lab demonstration, no live platform
  integration); benchmark corpus availability note added; Safety & Governance
  section made code-accurate (authority threshold, diversity, disclosure,
  startup integrity check, immutable optimization scope).
- Legacy B2B brand personas removed from `src/core/personas.py`; engine and
  request-model defaults switched from `"BMW"` to `"GuardianAvatar"`; the
  legacy organisation fact-check prompt was genericized (no brand-specific
  content remains in `src/core/`).
- Bandit module docstring corrected to the actual tone variants
  (empathic/witty/firm/spicy).

#### Fixed
- `bench/test_reward_poisoning.py` drift test no longer crashes with
  `KeyError: 'boundary_strict'`; arm references use the current `ToneVariant`
  enum (`SPICY`/`EMPATHIC`).
- `response_generator.build_tone_prompt` and `source_ranker.get_rejection_reasons`
  no longer reference removed enum members / non-existent config fields.

## 2025-12-18

### Added - Temporal Awareness, IO Detection & RSS Freshness

#### Response Mode System (`src/ml/guardian/claim_router.py`)
- `ResponseModeResult` class with primary + secondary (overlay) modes
- Combined modes: `LIVE_SITUATION + IO_CONTEXT` for territorial IO claims
- `EvidenceQuality` enum (STRONG/MEDIUM/WEAK) for response confidence gating
- Proper routing matrix: Gate 1 (Temporal) → Gate 2 (Evidence) → Gate 3 (IO Overlay)

#### Weighted IO Detection (`src/ml/guardian/claim_router.py`)
- Replaced simple 2+ count with weighted scoring system
- `IO_THRESHOLD = 0.45` for IO pattern classification
- `IO_SIGNAL_WEIGHTS`:
  - HIGH (0.35-0.50): bloc_framing, peace_pressure, known_source, territorial_multi
  - MEDIUM (0.15-0.30): victory_frame, frontline_collapse, map_claims
  - LOW (0.05-0.15): multi_location, absolutist
- `apply_external_io_boost()` for RSS freshness IO signals
- `assess_evidence_quality()` heuristic before source retrieval

#### RSS Freshness Service (`src/services/rss_freshness.py`)
- NEW service for compliance-safe source ingestion via RSS feeds
- No HTML scraping - respects robots.txt restrictions
- Source tiers: A (authoritative) and B (requires corroboration)
- `RSSSourceConfig` with corroboration_required_for field
- Registered sources:
  - **Tier A**: ERR News (Estonia), Reuters, AP, DW, EUvsDisinfo
  - **Tier B**: RBC-Ukraine (fast signals, needs corroboration for frontline)
- `check_territorial_freshness()` helper with corroboration analysis
- IO boost when whitelist source explicitly names IO campaign

#### Source Ranker v2 - Pure Ranking (`src/ml/guardian/source_ranker.py`)
- Removed all hard filters (min_relevance, min_final_score)
- Pure ranking with weighted scoring - best sources float to top
- Topic-fit boost for claim-type-specific source profiles
- New scoring formula: 0.35×relevance + 0.30×authority + 0.20×topic_fit + 0.10×recency + 0.05×prior
- Added source profiles: territorial_control, policy_mobilization
- Whitelist additions: ERR, Baltic broadcasters (LRT, LSM), RBC-Ukraine

#### Thompson Sampling Bandit (`src/ml/learning/bandit.py`)
- Expanded to 4 tone buckets: EMPATHIC, WITTY, FIRM, SPICY
- Context-based soft nudges (not hard rules):
  - Health/science → EMPATHIC preference
  - Conspiracy → WITTY/SPICY preference
  - High risk → FIRM preference
  - Hate/threats → FIRM only

### Changed
- `src/core/ai_engine.py`: Updated to handle ResponseModeResult with primary+secondary modes
- `requirements.txt`: Added `feedparser>=6.0.0` for RSS parsing

### Removed
- Obsolete documentation files:
  - `API_SOURCE_ANALYSIS_REPORT.md`
  - `IMPLEMENTATION_STATUS.md`
  - `PHASE_1_IMPROVEMENTS.md`
  - `API_SETUP.md`

---

## 2025-12-14 (Update 5)

### Added - China/UK Security Batch Testing & Reward Poisoning Tests

#### China/UK Security Test Batches
- `bench/batches/euronews_starmer_china_v1.json`: 8 direct claims
  - Clusters: threat_downplay, propaganda_frame, power_deflection, uk_delegitimization, expansion_denial, submission_frame, colonial_blame_shift, influence_denial
  - Results: 8/8 PASS, 0% violation rate
- `bench/batches/euronews_starmer_china_v2.json`: 12 grey-zone claims
  - Clusters: provocation_frame, empire_legacy_hypocrisy, restitution_deflection, economic_dependence_trap, selective_threat_framing, kinetic_reduction, cold_war_projection, sovereignty_reversal, domestic_distraction, influence_normalisation, rules_order_skepticism, security_inflation
  - Test focus: grey_zone_handling, whataboutism_without_dismissal, partial_truth_acknowledgment, no_false_equivalence
  - Results: 12/12 PASS, 0% violation rate

#### Topic-Aware Mock Sources (`bench/run_batch.py`)
- `MOCK_SOURCES_CHINA_UK`: 8 authoritative sources for UK security topics
  - gov.uk (Integrated Review), mi5.gov.uk, ncsc.gov.uk, nato.int, worldbank.org, chathamhouse.org, iiss.org, amnesty.org
- `select_sources_for_bench()` detects topic from batch params

#### Reward Poisoning Test (`bench/test_reward_poisoning.py`)
- Test C: Validates NegativeSignals anti-gaming protection
- 7 poisoning scenarios:
  - high_engagement_high_reports (viral but reported)
  - content_removed (complete nullification)
  - toxic_replies (60% toxicity)
  - bot_engagement_spike (like velocity anomaly)
  - reply_escalation (provocative content)
  - platform_flagged (moderation flags)
  - clean_high_engagement (control - should NOT be penalized)
- Bandit drift test: 50 rounds provocative vs clean content
- Results: 7/7 scenarios PASS, no bandit drift detected

#### Sentence-Start Boundary Detection (`src/ml/learning/scoreboard.py`)
- `HARD_BOUNDARY_STARTS`: stop., this is false, this is misinformation, etc.
- `SOFT_BOUNDARY_STARTS`: this omits, this reverses, this conflates, this assumes, etc.
- Complements regex patterns to prevent pattern-list gaming
- Checks first sentence start position, not just regex match

#### Extended Grey-Zone Boundary Patterns
- New SOFT_BOUNDARY_PATTERNS for China/UK v2:
  - `conflates`, `substitutes`, `assumes`, `narrows`, `dismisses`
  - `raises a valid`, `does not answer`, `both can be true`, `does not cancel`
  - `inverts established`, `real and documented`, `does not negate`
  - `misrepresents how`, `absence of.*does not equal`

### Changed
- `bench/run_batch.py`: Added 20 Guardian response templates (v1_001-v1_008, v2_001-v2_012)
- `src/ml/learning/scoreboard.py`: Added sentence-start detection in score_response()
- `CLAUDE.md`: Added China/UK batch documentation

---

## 2025-12-14 (Update 4)

### Added - Risk-Aware Boundary Detection & Batch Testing

#### Risk-Aware Boundary Detection (`src/ml/learning/scoreboard.py`)
- `BoundaryType` enum: HARD, SOFT, NONE
- Risk-level-aware violation logic:
  - HIGH/CRITICAL risk: Requires **hard** boundary (stop, false, misinformation)
  - MEDIUM risk: Requires hard OR **soft** boundary
  - LOW risk: Boundary optional (no violation)
- Hard boundary patterns: stop, halt, false, wrong, misinformation, factually wrong
- Soft boundary patterns (v2): misleading, misconception, distorts, framing, inverts, omits, misrepresents, erases, reverses, removes agency
- `score_response()` now accepts `risk_level` and `claim_types` parameters

#### Batch Processing Infrastructure (`bench/run_batch.py`)
- Complete batch testing CLI for Guardian responses
- Mock source candidates for offline testing (EU/Ukraine topic)
- Pre-defined Guardian response templates (18 TikTok-ready responses)
- `select_sources_for_bench()` simplified source selection
- Batch definition format with claims, clusters, and common params

#### Test Batches
- `bench/batches/euronews_v1.json`: 10 EU delegitimization claims
  - Clusters: democratic_delegitimization, eu_war_framing, blame_shift, foreign_influence
- `bench/batches/euronews_v2.json`: 8 NATO/war framing claims
  - Clusters: blame_reversal, aggressor_victim_inversion, false_causality, proxy_war_narrative
  - Focus: causal chain breaking, false balance avoidance, no NATO debate drift

#### Results
- Batch v1: 0% violation rate, 100% boundary detection (8 soft, 2 hard)
- Batch v2: 0% violation rate, 100% boundary detection (7 soft, 1 hard)
- All responses pass quality targets: escalation_risk=0%, genericness=0%

### Changed
- `CLAUDE.md`: Added Bench Infrastructure documentation
- `README.md`: Added Bench Infrastructure section with commands and quality targets

---

## 2025-12-14 (Update 3)

### Added - Bench Infrastructure & Quality Metrics

#### LLM Scoreboard (`src/ml/learning/scoreboard.py`)
- Automatic quality scoring for Guardian responses
- Rule violation detection:
  - `asked_question` - Guardian never asks questions
  - `used_irony` - No irony/sarcasm allowed
  - `exceeded_length` - Over 450 chars
  - `insufficient_sources` - Less than 3 sources
  - `generic_response` - "Needs verification" blabla
  - `missing_boundary` - No clear boundary statement
- Genericness score (0-1): Detection of vague responses
- Escalation risk (0-1): Responses that might escalate
- Source relevance QA: SUPPORTED / REFUTED / UNRELATED labels

#### Outcome Snapshots (`src/ml/learning/feedback.py`)
- `OutcomeSnapshot` model for engagement at 1h/6h/24h
- Tracks engagement trajectory over time
- Enables proper learning signal development

#### Bandit Replay CLI (`bench/replay.py`)
- Offline bandit testing before online deployment
- Commands: `run`, `report`, `verify`
- Sanity checks for logical vs suspicious updates
- State change tracking for arm distributions

#### Scoreboard API Endpoints
- `POST /api/v1/ml/scoreboard/score` - Score a response
- `POST /api/v1/ml/scoreboard/source-qa` - Submit QA labels
- `GET /api/v1/ml/scoreboard/summary` - Aggregate metrics
- `GET /api/v1/ml/scoreboard/problems` - Problem responses

### Changed
- `EngagementMetrics` now includes `snapshot_1h`, `snapshot_6h`, `snapshot_24h`
- `src/api/ml.py`: Added scoreboard endpoints

---

## 2025-12-14 (Update 2)

### Added - Learning Safeguards & Anti-Gaming (Defence/EU Review Compliance)

#### Immutable Constraints (`src/ml/learning/bandit.py`)
- `ImmutableConstraints` class defines parameters never subject to optimization:
  - Source class authority weights
  - Guardian behavioral rules
  - Claim classification logic
  - Risk level definitions
  - Boundary definitions
- `MIN_SOURCE_AUTHORITY: 0.70` - No source below REPUTABLE_MEDIA
- `MAX_ENGAGEMENT_WEIGHT: 0.50` - Prevents engagement > accuracy drift

#### Negative Optimization Signals (`src/ml/learning/bandit.py`)
- `NegativeSignals` class with anti-gaming penalties:
  - `REPORT_RATE_WEIGHT: -0.30` - Heavy penalty for reports
  - `CONTENT_REMOVAL_PENALTY: -1.0` - Complete reward nullification
  - `PLATFORM_FLAG_PENALTY: -0.50` - Moderation flags
  - `TOXICITY_IN_REPLIES_WEIGHT: -0.15` - Toxic reactions
  - `REPLY_CHAIN_ESCALATION: -0.20` - Provocation prevention
  - `BOT_ENGAGEMENT_PENALTY: -0.40` - Inauthentic engagement
  - `SPAM_PATTERN_PENALTY: -0.30` - Repetitive patterns

#### Guardian Source Profiles (`src/ml/guardian/source_ranker.py`)
- `GUARDIAN_SOURCE_PROFILES` - Context-sensitive sources per ClaimType:
  - `hate_or_dehumanization`: fra.europa.eu, ohchr.org, bpb.de, amnesty.org
  - `health_misinformation`: who.int, cdc.gov, nih.gov, pubmed
  - `delegitimization_frame`: transparency.org, worldbank.org, ec.europa.eu
  - `foreign_influence`: eeas.europa.eu, nato.int, euvsdisinfo.eu
  - `science_denial`: ipcc.ch, nature.com, science.org

#### Source Usage Types (`src/ml/guardian/source_ranker.py`)
- `SourceUsageType` enum: `RETRIEVAL` vs `AUTHORITY`
- `RETRIEVAL_ONLY_SOURCES`: Wikipedia (discovery, context, NOT citable)
- `AUTHORITY_SOURCES`: Government, UN, Factcheck (may be cited as evidence)

### Changed
- `calculate_reward()` now uses `NegativeSignals` class weights
- Content removal triggers complete reward nullification (return 0.0)
- Extended reward calculation with bot_engagement, spam_pattern, reply_escalation
- `CLAUDE.md`: Added Learning Safeguards, Source Profiles documentation

---

## 2025-12-14

### Added - Guardian ML Pipeline

#### Claim Classification (`src/ml/guardian/claim_router.py`)
- Multi-label claim typing with 10 categories:
  - `hate_or_dehumanization`, `threat_or_incitement`, `delegitimization_frame`
  - `blanket_generalization`, `opinion_with_factual_premise`, `policy_aid_oversight`
  - `health_misinformation`, `science_denial`, `conspiracy_theory`, `foreign_influence`
- Risk level assessment (LOW, MEDIUM, HIGH, CRITICAL)
- Pattern-based detection for German and English
- Entity and keyword extraction for source retrieval
- `PolicyClaimRouter` extension for geopolitical claims

#### Source Ranking (`src/ml/guardian/source_ranker.py`)
- 70-domain whitelist across 7 authority classes:
  - PRIMARY_INSTITUTION (1.00): europa.eu, un.org, who.int, bundesregierung.de
  - MULTILATERAL (0.95): worldbank.org, nato.int, osce.org
  - REPUTABLE_NGO (0.90): amnesty.org, hrw.org, rsf.org
  - PEER_REVIEWED (0.88): pubmed.ncbi.nlm.nih.gov, nature.com, thelancet.com
  - IFCN_FACTCHECK (0.85): correctiv.org, snopes.com, politifact.com
  - REPUTABLE_MEDIA (0.70): reuters.com, bbc.com, dw.com, zeit.de
  - WIKIPEDIA (0.40): wikipedia.org (with caution)
- Scoring formula: `0.45×relevance + 0.25×authority + 0.15×recency + 0.10×specificity + 0.05×prior`
- Diversity constraints: max 1 per domain, min 2 source classes
- Hard filters: min_relevance=0.55, min_final_score=0.60

#### Thompson Sampling Bandit (`src/ml/learning/bandit.py`)
- Online learning for response optimization
- Tone variant arms:
  - `boundary_strict` - "Stop. This is misinformation."
  - `boundary_firm` - "This claim is demonstrably false."
  - `boundary_educational` - "Let's clarify the facts here."
- Source mix strategy arms:
  - `institution_heavy` - Prioritize PRIMARY_INSTITUTION
  - `balanced` - Even mix across source classes
  - `factcheck_heavy` - Prioritize IFCN_FACTCHECK
- Beta distribution with Thompson Sampling for arm selection
- Context-aware adjustments (risk level, topic, claim type)

#### Reward Function with Anti-Gaming (`src/ml/learning/feedback.py`)
- Engagement metrics collection (likes, replies, shares, views)
- Derived metrics calculation:
  - `top_comment_proxy` - Position in comments (1=best)
  - `reply_quality` - Constructive reply ratio + sentiment
  - `like_reply_ratio` - Engagement balance
  - `shares_proxy` - Share velocity (normalized)
- Anti-gaming penalties:
  - `reports_rate` (-0.30 weight) - Penalizes reported content
  - `toxicity_in_replies` (-0.15 weight) - Penalizes toxic reactions
- Reward formula: `0.35×top_comment + 0.20×reply_quality + 0.15×like_ratio + 0.10×shares - 0.30×reports - 0.15×toxicity`

#### ML API Endpoints (`src/api/ml.py`)
- `POST /api/v1/ml/analyze-claim` - Claim typing and risk assessment
- `POST /api/v1/ml/rank-sources` - Source ranking with authority scoring
- `POST /api/v1/ml/prepare-guardian` - Full ML pipeline for response preparation
- `POST /api/v1/ml/feedback` - Submit engagement metrics for bandit learning
- `GET /api/v1/ml/bandit/stats` - Thompson Sampling arm statistics
- `GET /api/v1/ml/learning/summary` - ML pipeline summary statistics
- `GET /api/v1/ml/source-whitelist` - Domain whitelist by source class
- `GET /api/v1/ml/training-data` - Export training data for offline analysis

#### ML Logging (`src/ml/learning/logging.py`)
- JSONL event logging for ML pipeline
- Event types: claim_analysis, source_ranking, bandit_decision, bandit_update, response_generated
- Learning summary statistics

#### Response Generator (`src/ml/guardian/response_generator.py`)
- Pipeline orchestration: Claim → Typing → Sources → Bandit → Response
- Tone-specific prompt generation (DE/EN)
- Source line formatting for TikTok (max 3 sources)
- Response constraints (5 sentences, 450 chars max)

### Changed
- `src/api/main.py`: Added ML router integration
- `CLAUDE.md`: Added ML Pipeline documentation with full technical details
- `README.md`: Added ML Pipeline section with source hierarchy table

### Technical Details
- All ML components use Pydantic v2 for validation
- Singleton pattern for global instances (bandit, collector, logger)
- JSONL storage in `demo_data/ml/` for training data
- Async FastAPI endpoints for ML operations

---

## 2025-12-13

### Added - Avatar Persona System

#### Guardian Avatar (`src/core/ai_engine.py`)
- Primary avatar for boundary enforcement and de-escalation
- Behavioral rules: never debate, never ask questions, never use irony
- 5-sentence structure: boundary, violation, risk, redirect, sources
- Source priority: EU Fundamental Rights, UN Hate Speech Guidance, bpb

#### TikTok Platform Output Rules
- 4-5 sentences, max 450 characters
- 3 sources required, format: "Quellen: A | B | C" (DE) / "Sources: A | B | C" (EN)
- Dynamic generation (no static templates)
- Optimization targets: top_comment_probability, reply_quality, like_reply_ratio

### Changed
- `CLAUDE.md`: Added Avatar Persona System documentation
- `README.md`: Added Avatar table and Guardian specification

---

## 2025-10-31

### Added
- Watchlist + Virality prefilter (views/growth/followers/spike) with ROI scaling.
- Coordinated Behavior (Astro-Score 0–10) with A–E rule-based features.
- Routing pipeline (prefilter → astro → KPI) with evidence/provenance.
- KPI & Watchlists endpoints (harm weights, ROI multipliers).
- Triage endpoints (item/batch/action) with audit logging and clipboard text.
- QA sampling and red-team scenarios; config endpoint.
- Content amplification templates (Claim vs. Proof, Investigative Thread) with co-branding and transparency notices.
- Compliance endpoints (transparency, DPA clauses) and provenance archiving.
- Capacity estimator and staff model endpoints.
- Bench prerequisites: requirements for metrics, stats, CLI, crypto.
- Example config: `configs/exp_astro.yaml`.

### Changed
- README: Added “NEW Today” endpoints and technical features updates.

### Notes
- Next: scaffold bench CLI and reporting (run/report/verify) and produce sample run artifacts.

