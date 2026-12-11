# Solution architecture and build sequence (August 2026)

> [!NOTE]
> **Converted from GitHub issue [#1](https://github.com/IronCloudForge/policyforge/issues/1)**, "PolicyForge — Solution Architecture", opened by pzedeck on 2026-08-17 and closed once this file reached `main`. The issue had no comments. Everything below the line is the issue body exactly as written; nothing was edited, corrected or updated. Checklists were open work items in the issue and are not a live task list. Like the rest of this archive, it describes the frozen USDA research corpus and is not current USDA policy.

**What it covers:** The tracking issue that recorded the verified state of the repository on 2026-08-17, the epistemic layer model, the three-tier data schema, the proposed executability classification object, the DETGATE and IDGATE pipeline gates, and a nine-session build sequence. NIST 800-53 mapping, OSCAL and Rego, which it assumes, were later dropped from scope (see the archive README).

---

# Tracking: semantic translation layer, executability classification, and revised build sequence

**Labels:** `epic` `architecture` `ontology` `needs-discussion`

## Summary

Corpus ingestion and ontology scaffolding in this repo are complete at full scale. The semantic translation layer — LLM-mediated extraction, per-statement NIST 800-53 control mapping, and a human-reviewable approval path — has not been run. These are distinct milestones and have been conflated before, so this issue records the verified state of the repo, the work needed to close the gap, and a proposed new object type that changes the build order.

This is a tracking issue. Sub-issues should be opened per session block in the sequencing section below.

## Scope boundary

PolicyForge provides a machine-assisted analytical capability over a policy corpus. It does not decide policy, does not determine that a directive is redundant or obsolete, and does not enforce policy at runtime. Every machine-generated finding is a pre-decisional analytical assertion — evidence plus a hypothesis for human review, never a fact.

The deliverable terminates at one of two points:

- **Translation path:** an approved, OSCAL-conformant, NIST-800-53-mapped policy statement committed to a source repo.
- **Analysis path:** a human-reviewed disposition on an overlap, conflict, or executability finding, recorded in the review queue.

Out of scope: Component Definitions, System Security Plans, compliance posture reporting, runtime enforcement. Those belong to downstream consumers (compliance-trestle, OSCAL Compass, CI/CD compliance pipelines) that read what PolicyForge commits.

`IronCloudForge` is prior art — an archived proof of concept. It is not this codebase, dataset, or ontology. PolicyForge is a clean rebuild informed by its lessons.

## Verified repo state (inspection date 2026-08-17)

| Claim | Verified state |
|---|---|
| Corpus coverage | 313 source PDFs, 330 plain-text files, 331 OSCAL JSON files, 353 Rego files. All three named conflict directives present (DR3575-004, DR3530-006, DR3565-003). |
| Generation provenance | Single batch run. All OSCAL `last-modified` timestamps identical to the second (2026-08-15T17:05:05Z). Rego pipeline stats show one run at 2026-08-15T17:16:23Z. One git commit. Mechanical bulk generation. |
| Extraction method | Keyword-anchored sentence-boundary detection on `shall` / `must` / `is required to` / `are prohibited`. No actor, action, object, scope, condition, or modal-strength fields. Not the semantic translation the Tier 2 schema specifies. |
| NIST 800-53 control mapping | Zero control-ID references in any of the 331 OSCAL files. `nist_families` is a directive-level tag copied into metadata, not a per-statement `control_mapping[]` with confidence and rationale. |
| Rego content | Compliance-attestation shell (`compliant := count(violations) == 0`, driven by `input.assertions[req.id]`). Does not evaluate live system state. A structured checklist, not policy-as-code enforcement. |
| Extraction completeness | 37 of 330 directives (11%) produced zero extracted requirements under the keyword method. |
| Statement fragmentation | Confirmed: single obligations split across requirement IDs mid-clause. Verified in DR3575-004 — `dr3575_004-req-004` ends `"...continuously mon"`, `req-005` picks up the fragment. |

## Epistemic layer model

Every ontology object carries a warrant tier, orthogonal to the data-schema tiers below. One describes granularity; the other describes how much a claim may be trusted.

- **Machine assertions** carry mandatory provenance: derivation method, model and version, prompt/analysis version, timestamp, confidence, review status.
- **Human-confirmed records** are created only by a human action in the review queue.
- **Rule:** a machine assertion may never silently become a human-confirmed record.

Vocabulary discipline: machine output uses hedged language (*potential overlap*, *candidate for review*, *pre-decisional hypothesis*). Once a human confirms a finding, downstream reporting may name it plainly — the hedge is a property of the assertion's provenance, not permanent.

Formal definitions belong in `ONTOLOGY_SPEC.md`, which does not exist yet (see Documents needed).

## Data schema — three tiers of granularity

- **Tier 0 — Actor Registry.** Controlled vocabulary, seeded before extraction, reviewed and approved before becoming canonical. Prevents actor-identity noise from producing false conflicts or masking real ones.
- **Tier 1 — Document metadata.** One record per directive. `parent_doc_id` inferred from numbering (`3300-001-A` → `3300-001`) drives sub-family detection. `series` (first digit group) drives cross-series drift detection.
- **Tier 2 — Policy statement.** The atomic unit that overlap analysis, executability classification, and the tailoring loop all operate on.

Current `requirements[]` in the repo satisfy `statement_text`, `source_section`, and `modal_verb`. They do **not** satisfy `page_number` (no media-set PDF ingestion yet), `control_mapping[]` (empty), or the proposed executability class object (does not exist).

## Proposal: executability classification as a new object type

A large share of the corpus is written as human-executed procedure because no automated alternative existed at time of authorship. Much of the same obligation is now expressible against infrastructure-as-code, CSPM, or IAM state.

This is not a restatement of NIST 800-53 Rev 4's Management/Operational/Technical control class. That tag described implementation mechanism as understood circa 2013 and was never an automatability signal. Executability classification measures present-day machine executability against a stated environment assumption — a different axis, and one that changes over time independently of the control's category.

Two design requirements:

1. **Classification operates on atomic obligations, not raw extracted sentences.** Classifying a fragment produces a meaningless or misleading label. Atomic extraction must land before classification runs.
2. **`assumed_environment_context` is a mandatory field** (e.g. `cloud-native, IaC-managed`). The same statement may classify differently for an on-prem legacy system, and the assertion must say so rather than imply universality.

**Downstream effect on overlap analysis:** duplication among Class 1 (enforceable-as-code) statements is a different finding than duplication among Class 4 statements. The former is a candidate for consolidation into a single enforcement point; the latter may be discretionary guidance that legitimately requires two different human calls in two different contexts. Overlap scoring should be scoped per class, not run as one undifferentiated pass.

## Pipeline gates

Two hard gates sit inside the pipeline, not after it. Both are carried-forward defects and neither can be verified against current artifacts, because the current artifacts have not run through this layer.

- **DETGATE (determinism).** Identical input must produce identical output at temp=0 with a fixed seed. Prior runs produced different statement counts across identical reruns. Gate belongs where the defect is introduced — discovering nondeterminism late means rebuilding everything downstream of extraction.
- **IDGATE (enhancement-ID indexing).** A prior build showed 100% title mismatch on enhancement-level control mappings, the signature of a systematic off-by-one in catalog join logic. Must be root-caused on a validation sample before any full-corpus fusion run.

## Proposed sequencing

- [ ] **Session 0 — Environment verification.** Data classification confirmation, approved LLM endpoint, embedding model availability, quota headroom.
- [ ] **Session 1 — Actor Registry seed and approval.**
- [ ] **Session 2 — Semantic statement extraction.** Replaces keyword extraction. **DETGATE is an inline hard stop.** Exit metric: zero-requirement directive count, currently 37/330.
- [ ] **Session 3 — Control fusion.** Per-statement `control_mapping[]` with confidence and rationale. **IDGATE is an inline hard stop.**
- [ ] **Session 4 — Executability classification.**
- [ ] **Session 5 — Overlap and conflict detection.** Blocking plus ANN retrieval for candidate generation.
- [ ] **Session 6 — Adjudication and gold-set validation.**
- [ ] **Session 7 — Review/approve gate and commit path.**
- [ ] **Session 8 — Dashboard and full-corpus validation.**

Changes from the earlier ten-session plan, and the reasoning:

- **Executability classification moves ahead of overlap detection.** It is O(n) — one call per atomic statement — versus overlap's O(n²) candidate generation. Cheaper to build, cheaper to validate, and its output re-scopes how overlap detection should run at all.
- **Natural-language Q&A is replaced with deterministic saved queries.** Grounded, citation-accurate NL Q&A is a harder engineering problem than the rest of that session combined and is the highest-probability live-failure point in a demo. A fixed set of saved object searches presented conversationally achieves the same visible effect without depending on live improvisation.
- **The known gold set is used, not rebuilt.** Ten DM/DR pairs at 74–93% overlap, DR3300-001's 34 internal pairs, and three documented conflicts (14-day remediation window present in only one directive; POA&M threshold split; three-way waiver authority with no defined hierarchy) go into Session 6 as ground truth. This converts adjudication validation from subjective review into measured recall against known-true cases.
- **Exit criteria are independently recomputed, not self-reported by the agent that did the work.**

## Open technical risks

| Risk | Status | Gated at |
|---|---|---|
| LLM nondeterminism across reruns | Unresolved, carried forward | Session 2 (DETGATE) |
| Enhancement-ID indexing defect | Unresolved; unverifiable against current repo, since no control mappings exist to check | Session 3 (IDGATE) |
| O(n²) pairwise comparison at ~30–60k statement scale | Addressed in design via blocking + ANN | Session 5 |
| Statement fragmentation from keyword extraction | Confirmed present | Resolved by replacing extraction method, Session 2 |
| Zero-requirement directives (37/330 under current method) | Confirmed | Session 2 exit metric |
| Corpus-scale LLM cost and throughput | Unestimated — needed before the full run, not after | Session 2 |
| Data classification and approved endpoint | Not yet confirmed | Session 0 |
| Commit target: external repo vs. platform-internal repo | Open decision | Session 7 |
| Executability classification's environment assumption | New — must not be presented as universal | Design requirement |

## Documents needed

These belong in the project control directory as maintained files, not restated in issue threads:

- [ ] `PROJECT_CHARTER.md` — must resolve the translation-vs-analysis scope question: does the deliverable terminate at an OSCAL/NIST-mapped repo commit, or at reviewed findings? This issue assumes the former, scoped to the Class 1 flagship path.
- [ ] `ONTOLOGY_SPEC.md` — formal definitions for every object type, including the proposed executability class.
- [ ] `DATA_DICTIONARY.md`
- [ ] `DECISIONS.md` — dated entries for the executability-classification decision, the resequencing decision, and the NL-Q&A substitution.
- [ ] `VALIDATION_LOG.md` — gold-set recall per session.
- [ ] `SESSION_HANDOFF.md`

## Discussion wanted

1. Does executability classification belong as a first-class object, or as a derived attribute on the Tier 2 statement?
2. Is `assumed_environment_context` best modeled as a free-text field, a controlled vocabulary, or a reference to a separate environment-profile object?
3. Blocking strategy for candidate generation — series/family blocking, embedding-based ANN, or both in sequence?
4. Preferred structure for provenance on machine assertions: embedded in the object, or a separate provenance record joined by run ID?
