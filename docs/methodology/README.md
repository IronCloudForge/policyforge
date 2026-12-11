# Policy Forge Methodology Documentation

This directory set defines the current Policy Forge analytical methodology.

## v3 — Evidence, Linguistic Understanding, Representation, Extraction, Validation

1. [`v3-phase-0-corpus-integrity.md`](v3-phase-0-corpus-integrity.md)  
   Establish source lineage, characterize meaning-bearing extraction defects, and define the analysis-ready population.

2. [`v3-phase-1-corpus-linguistic-deontic-analysis.md`](v3-phase-1-corpus-linguistic-deontic-analysis.md)  
   Empirically characterize how the corpus uses language and structure to express normative meaning and benchmark candidate prior-art methods.

3. [`v3-phase-2-policy-representation-discovery.md`](v3-phase-2-policy-representation-discovery.md)  
   Derive the minimum defensible machine-readable policy representation from observed corpus phenomena.

4. [`v3-phase-3-obligation-extraction.md`](v3-phase-3-obligation-extraction.md)  
   Extract structure-aware normative propositions while preserving inherited context, ambiguity, and provenance.

5. [`v3-phase-4-validation.md`](v3-phase-4-validation.md)  
   Validate obligation recall, precision, actor relations, semantic fidelity, inherited context, and source provenance.

## Supporting Specifications

- [`ssti-structural-standoff-token-index.md`](ssti-structural-standoff-token-index.md)  
  Draft schema for a lossless positional token index that every annotation layer attaches to, with the dual-encoding acceptance test.

- [`failure-mode-catalog.md`](failure-mode-catalog.md)  
  Living catalog of the ways extraction and measurement silently go wrong, each with a guard. Corpus-specific instances go in the Phase 0 defect registry.

## v4 — Deferred Semantic Policy Intelligence

6. [`v4-semantic-policy-intelligence-overview.md`](v4-semantic-policy-intelligence-overview.md)  
   Defines future cross-corpus reasoning capabilities and the hard gate preventing premature redundancy, conflict, or consolidation analysis.

---

## Governing Methodological Sequence

> **Corpus Integrity → Corpus Linguistic & Deontic Analysis → Policy Representation Discovery → Obligation Extraction → Validation → Semantic Policy Intelligence**

## Standing Principles

- Let the corpus teach us the data model.
- Quality thresholds are evidence-derived, not invented.
- Preserve source evidence separately from interpretation.
- Responsible party is a semantic relation, not merely an entity mention or grammatical subject.
- Hedging, prohibition, conditions, exceptions, temporal constraints, and inherited context can be material policy meaning.
- False negatives are a first-order risk.
- Every consequential cross-corpus finding is pre-decisional and requires policy-owner review.
- Every corpus this method is applied to is a dated research snapshot, not an authoritative live source of the documents it contains.
