# TruthShield API

**Cognitive Security Infrastructure for Democratic Information Spaces**

Classification: Dual-Use / Defence Ready
Status: Research Prototype (TRL 4 — components validated, laboratory demonstration; no live platform integration)
Affiliation: Tomorrow University of Applied Sciences / TruthShield, Aachen

---

## What it is

TruthShield is a research prototype investigating whether visible, evidence-based counter-speech can correct distorted norm perceptions in algorithmically mediated public discourse.

The project addresses a structural gap identified across the counter-disinformation landscape: existing systems detect disinformation effectively but fail to translate detection into communicative impact at the point of exposure. TruthShield explores an integrated pipeline that connects detection with scalable, platform-native intervention and long-term resilience building.

## What it is not

TruthShield does not remove content, does not judge opinions, and does not operate as a political actor. The system is designed for proportional, auditable, and transparent intervention under governance constraints. Every generated intervention is declared as AI-assisted and requires human approval before publication.

## Research context

The theoretical foundation draws on empirical research demonstrating that a small fraction of accounts produces a disproportionate share of misleading content, systematically distorting collective norm perceptions in digital spaces. The project investigates whether targeted, visible counter-speech at high-impact nodes can function as social proof that restores accurate norm perception and reactivates bystander engagement.

The prototype is subject to ongoing academic evaluation. An Extended Abstract has been submitted to the bidt Digital Transformation Research Conference 2026 (Session: Communication and Society). A Horizon Europe proposal to validate the system independently with a pan-European consortium was submitted in September 2026 and is under evaluation.

## Architecture

The pipeline integrates four operational layers:

**Detection** — Hybrid multi-channel data acquisition across academic, commercial, and institutional access points. Prioritization follows a concentration-based logic derived from source distribution research.

**Intervention** — Multiple adaptive persona profiles generate platform-native responses calibrated to topic domain and target audience. The design is grounded in research showing that source credibility and perceived similarity causally influence correction reception.

**Education** — Each intervention simultaneously functions as a micro-inoculation unit, exposing the underlying manipulation technique. Dedicated profile channels provide short-format explainer content for cumulative resilience building over time.

**Evaluation** — Offline benchmarking against a corpus of 1,247 high-frequency claims (health, climate, politics). Mixed-effects regression models estimate predictors of engagement potential across persona types and claim categories. Corpus and evaluation schema available to consortium partners and reviewers on request (see `docs/BENCHMARK_SCHEMA.md`).

## Safety and governance

These principles are non-negotiable:

- Human-in-the-loop validation for all interventions; nothing enters the publish queue without a reviewer who is logged in with a personal token, and interventions whose source-diversity constraints cannot be met are flagged for mandatory human review
- Full transparency: every generated intervention carries an AI disclosure from the moment it is generated. It reads "draft, not yet reviewed" until a named person approves it, and "human-reviewed" only after that
- Source-first methodology: no source below a defined authority threshold (REPUTABLE_MEDIA) is cited, and citations enforce at most one source per domain with at least two source classes per intervention
- EU AI Act Article 14 compliance (human oversight) with systematic audit logging
- No covert operations, no astroturfing, no undisclosed automation
- Optimization is limited to style and delivery (tone variant, source-mix strategy); factual content, source authority weights, and boundary rules are immutable and integrity-checked at startup

## Documentation

| Document | Access |
|----------|--------|
| Strategic overview | `docs/STRATEGIC_WHITEPAPER.md` (public) |
| Local / offline demo run-book | `docs/LOCAL_DEMO.md` (public) |
| Technical annex | Available to consortium partners under NDA |
| Academic publications | Available upon request |

## Running it locally

```bash
./scripts/start_local_demo.sh          # PowerShell: ./scripts/start_local_demo.ps1
```

The API then serves the demo page at <http://localhost:8000/demo> from its own
origin, which avoids the CORS and mixed-content constraints of calling a local
API from the hosted page. `docs/LOCAL_DEMO.md` covers presenting without an
internet connection, including running the pipeline against a local
OpenAI-compatible model.

## Access

The demo page and the fact-check are open to everybody. Approving a reply, changing a setting or reading internal data needs a personal access token:

```bash
python scripts/create_access_token.py "Your Name"
```

The script prints the token for the person and an entry for `ACCESS_TOKENS` on the server. The server knows only the SHA-256 hash of a token. To take a token back, delete its entry and restart. Without `ACCESS_TOKENS` these functions stay closed.

Send the token as `Authorization: Bearer ...`, or use the "Authorize" button on `/docs`. The name in an approval always comes from the token.

## Repository notice

This repository contains an evolving research prototype. Implementation details are intentionally limited in the public version to maintain platform compliance and prevent adversarial adaptation. Inquiries regarding collaboration, consortium participation, or academic exchange are welcome at contact@truthshield.eu.

## License

Research use. See `LICENSE` for terms.
