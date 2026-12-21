# SPARTACUS Comparative Evidence Methodology and Verification Protocol

## 1. Analytical Scope and Case Selection

SPARTACUS uses a **purposive comparative documentary institutional design** rather than a representative global sample or systematic review.

- **Principal Worked Case (Japan)**: Japan's statutory transition from the Technical Intern Training Program (TITP) to the Employment for Skill Development (ESD) Program (scheduled for 1 April 2027), alongside Specified Skilled Worker SSW(i) and SSW(ii) pathways, provides detailed primary rules on transfers, employer-to-employer initial-cost reimbursement, and a 100-point provider rubric. A subsequent 15 December 2026 Cabinet Decision reallocating projected nursing-care acceptance ceilings (`160,700` maintained; `20,000` shifted from ESD `33,800 → 13,800` to SSW(i) `126,900 → 146,900`) is recorded explicitly as a subsequent policy update of administrative projections, not realised intake.
- **International Comparators**:
  - *Republic of Korea (E-7-4)*: Isolates employer recommendation and annual quota rationing within a points-based transition.
  - *Qatar (2020 reforms)*: Isolates de jure abolition of exit permits and No-Objection Certificates versus uneven de facto switching.
  - *United Arab Emirates (2011 reform)*: Isolates context-dependent general-equilibrium wage trade-offs between incumbents and new entrants.
  - *Colombia (Saber Hacer Vale RCT)*: Isolates independent practical Recognition of Prior Learning (RPL) without linked legal mobility pathways for migrants.
- **Explicitly Non-Equivalent Domestic Contexts**:
  - *China (hukou municipal points)* and *India (caste-linked occupational persistence)* are tagged `observed_contextual_non_equivalent` and are never collapsed into composite cross-country indices or equated with contemporary visa sponsorship.

## 2. Strict Three-Layer Separation

Every row in `data/comparative_institutional_evidence.csv` carries an explicit `evidence_status` from a controlled vocabulary:

| `evidence_status` | Meaning |
| :--- | :--- |
| `observed_statutory` | Enacted or published legal/administrative rules and official statistics. |
| `observed_empirical` | Peer-reviewed empirical evaluation or fieldwork findings. |
| `observed_statutory_and_empirical` | Combines primary statutory rules with peer-reviewed empirical research. |
| `observed_contextual_non_equivalent` | Domestic/historical non-equivalent comparison cited solely as an institutional warning. |
| `proposed_untested` | Untested conceptual institutional proposal requiring preregistered pilot evaluation. |

No row may conflate current law with policy recommendations, and every row must populate `uncertainty_and_limits`.

## 3. Source Traceability and Access Transparency

Every comparative row links via pipe-separated `source_ids` to `data/source_manifest.csv` (`54` public entries). Each source entry explicitly records:

- `official_url_or_doi`: Official agency URL, DOI, or canonical bibliographic identifier.
- `access_level`:
  - `full_text_verified`: Verified directly from publicly retrievable official PDFs, open-access publications, or institutional repository accepted manuscripts.
  - `official_web_page_verified`: Verified directly from official public web pages.
  - `abstract_and_metadata_verified`: Verified via Crossref/OpenAlex bibliographic metadata and abstracts where publisher PDFs were paywalled or bot-gated (HTTP 403); no unverified page-level claims are asserted.
- `retrieval_utc`, `public_sha256`, and `public_bytes`: Recorded **only** where directly verified on publicly retrievable official/open-access files; never fabricated or backfilled. Third-party copyrighted PDFs are **not** redistributed in this repository.

## 4. What the Automated Public Validator Checks vs. Does Not Check

Running `python3 scripts/validate_evidence.py` deterministically verifies:

1. Exact CSV schema, required headers, and uniform column counts across every row.
2. Non-empty required fields and explicit `uncertainty_and_limits` on every comparative case.
3. Zero duplicate `case_id` or `source_id` entries.
4. Controlled vocabulary compliance for `evidence_status`, `source_scope`, and `access_level`.
5. 100% referential integrity (`source_ids` in `comparative_institutional_evidence.csv` resolve to valid `source_id` rows in `source_manifest.csv`).
6. Format validity for `official_url_or_doi`, `retrieval_utc` (ISO-8601 UTC when present), `public_sha256` (64-char lowercase hex when present), and `public_bytes` (positive integer when present).
7. Semantic guardrails: `observed_*` cases must cite at least one external source; `proposed_untested` cases must explicitly disclaim empirical efficacy; forbidden unapproved SPARTACUS acronym expansions and private local filesystem paths are rejected.

**Explicit Limitations**:
- Automated checks verify **structure, referential integrity, and text guardrails**, not scholarly accuracy of underlying third-party sources (which requires human domain review against the cited primary documents).
- This public validator does **not** verify unavailable private archives or confidential manuscript documents.

## 5. Reproducing Public Checks Locally

```bash
python3 scripts/validate_evidence.py
python3 -m unittest discover -s tests -v
```
