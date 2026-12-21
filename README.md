# SPARTACUS: Institutional Evidence and Reproducible Checks

**SPARTACUS** is a conceptual and comparative institutional-design research project—using *SPARTACUS* strictly as a historical project name, not an acronym—examining how acquired worker competence can enlarge ordinary workers' occupational choice and voluntary mobility while keeping fundamental labour rights unconditional.

## Policy Problem and Scope

Temporary labour-migration regimes frequently tie workers' legal residence and job mobility to a single sponsoring employer or narrow administrative category. This repository publishes the **publicly redistributable comparative evidence matrix, bibliographic source manifest, methodological documentation, and standalone structural validation suite** supporting the SPARTACUS institutional framework.

### Core Design Principles (Conceptual Architecture)

1. **Unconditional fundamental rights**: Freedom from coercion, workplace safety, lawful wages, contract transparency, access to remedy, and anti-discrimination protections never depend on passing a skill test, holding a credential, or entering a competition.
2. **Strict attainment–contribution separation**:
   - *Individual workers* are assessed strictly on **absolute, independently verified occupational mastery** (technical quality, safety compliance, autonomous execution, consistency)—never penalised by replacing absolute attainment with relative improvement.
   - *Training providers and supervising organisations* are evaluated separately on **baseline-, exposure-, selection-, and attrition-adjusted skill gains**, while explicitly distinguishing observational adjusted indicators from causally identified provider effects.
3. **Two-tier transparent eligibility**: Published absolute competency thresholds for ordinary workers (Tier 1) are separated from scarce competitive honours (Tier 2), with ex ante transparent allocation and appeal rules whenever statutory administrative caps exist.
4. **Post-exit and returnee accountability**: Full-cohort, consent-based, privacy-protected post-departure alumni tracking treats both lawful domestic employer transfers and voluntary return to origin communities (with locally defined skill usefulness) as legitimate successes rather than attrition or failure.
5. **Strictly voluntary social recognition**: Any optional public or cultural recognition—including unified local-and-migrant competitions or optional card formats—remains completely voluntary, revocable, privacy-protective, and detached from visas, wages, safety, or civil rights.
6. **Prospective evaluation before scaling**: All proposed mechanisms require preregistered pilots with explicit failure and redesign triggers.

## Observed Institutions vs. Interpretation vs. Proposed Mechanisms

This repository strictly separates three layers in `data/comparative_institutional_evidence.csv`:

- **Observed statutory / empirical institutions** (`observed_statutory`, `observed_empirical`, `observed_statutory_and_empirical`): Japan's phasing-out Technical Intern Training Program (TITP), Japan's enacted Employment for Skill Development (ESD) Program (scheduled for 1 April 2027, including the subsequent 15 December 2026 nursing-care ceiling reallocation), Japan's Specified Skilled Worker SSW(i)/SSW(ii) pathways, South Korea's E-7-4 points route, Qatar's 2020 sponsorship reforms, the UAE's 2011 mobility reform, and Colombia's *Saber Hacer Vale* certification trial.
- **Explicitly non-equivalent contextual cases** (`observed_contextual_non_equivalent`): China's *hukou* municipal points channels and India's caste-linked occupational persistence, cited solely as domestic institutional warnings without cross-country composite scoring or moral equivalence.
- **Proposed, untested synthesis** (`proposed_untested`): The SPARTACUS institutional architecture itself, clearly demarcated from current law.

Japan serves as the principal worked institutional application, situated alongside these purposively selected international comparators.

## Explicit Non-Claims and Scope Boundaries

- **No empirical efficacy claim**: SPARTACUS is an untested conceptual institutional design; no implementation results or causal effect estimates are claimed.
- **No numerical optimisation, simulation, or invented data**: This repository contains zero synthetic datasets, zero econometric estimations, and zero mathematical mechanism-design simulations.
- **No card-game implementation**: Educational or card-game mechanics are outside this repository's scope.
- **Validator scope boundary**: `scripts/validate_evidence.py` performs deterministic structural, schema, referential-integrity, and semantic-guardrail checks on the public CSV files in this repository. It does **not** reproduce confidential manuscript documents or verify unavailable third-party/private raw files; scholarly source verification is documented separately in `data/source_manifest.csv` and `docs/evidence_method.md`.

## Repository Structure

```text
data/
  comparative_institutional_evidence.csv   # 10-case comparative matrix (observed vs. proposed)
  source_manifest.csv                      # 54 public bibliographic records, URLs/DOIs, access bounds
docs/
  evidence_method.md                       # Case selection, traceability, and verification protocol
scripts/
  validate_evidence.py                     # Standalone Python 3 stdlib validator
tests/
  test_validate_evidence.py                # Unit tests + deliberately corrupted negative controls
.github/workflows/
  ci.yml                                   # Automated CI running validator and tests
CITATION.cff                               # Public repository citation metadata
```

## Reproducing the Public Checks

Requires **Python 3.9+** (standard library only; no external packages required):

```bash
python3 scripts/validate_evidence.py
python3 -m unittest discover -s tests -v
```

## Licensing and Third-Party Sources

**No general reuse license has yet been granted** for the original scripts, data tables, and documentation in this repository (all rights reserved pending explicit author license selection). All third-party government documents, intergovernmental reports, and academic publications listed in `data/source_manifest.csv` remain subject to their respective authors', agencies', and publishers' terms; no third-party copyrighted full texts are redistributed here.
