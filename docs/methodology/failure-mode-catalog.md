# Failure Mode Catalog: Extraction and Measurement Integrity

**Status:** Living catalog. Add to it; do not scatter findings across session notes.  
**Scope:** v3, all phases, with most entries bearing on Phase 0 (corpus integrity) and Phase 4 (validation)  
**Derived from:** the failure mode catalog of 2026-08-27, recorded in issue [#5](https://github.com/IronCloudForge/policyforge/issues/5) and preserved in the USDA archive with its original figures. This version keeps the mechanism classes and guards and drops everything specific to that corpus.

> **Every entry is a way the pipeline can silently lose, distort or misattribute evidence. None of them licenses a conclusion about redundancy, conflict, obsolescence or consolidation.**

---

## 1. How this catalog relates to the rest of the methodology

The catalog holds **mechanism classes**: reusable descriptions of how evidence goes wrong, each with a guard. It is corpus-independent.

The Phase 0 **Corpus Integrity Defect Registry** (`data/corpus-integrity-defects.json`, see [Phase 0 §4.2](v3-phase-0-corpus-integrity.md)) holds **instances**: a specific defect, in specific documents, of a specific corpus snapshot, with its measured prevalence and status.

Every registry entry should name the catalog mechanism it is an instance of. A defect that fits no mechanism here is a new mechanism and gets added to §4 first.

All entries threaten the four things PolicyForge exists to protect: **document truth, section truth, statement truth and responsibility truth.**

## 2. Abstract distortion categories (Part A)

Every mechanism maps to at least one effect category. New mechanisms are classified against this list.

| ID | Effect |
|---|---|
| A1 | Drops real obligations |
| A2 | Merges separate obligations into one statement |
| A3 | Splits one obligation into unusable fragments |
| A4 | Creates false obligations from metadata, preamble or boilerplate |
| A5 | Misplaces obligations under the wrong unit |
| A6 | Loses actor responsibility |
| A7 | Corrupts document chronology or version state |
| A8 | Corrupts ownership, authority or issuing-body metadata |
| A9 | Fails to preserve source-span traceability |
| A10 | Generates unstable statement identifiers |
| A11 | Allows human review to be silently overwritten by rebuilds |
| A12 | Reports a plausible aggregate metric computed from the wrong data |
| A13 | Presents a record as complete when part of its content is outside the corpus |

A13 is new in this version. The pilot plan's incorporated-by-reference gap is its first case.

## 3. Status values

Each mechanism carries one status, always about a named corpus:

* **observed:** measured in a corpus, with a registry entry or a dated finding.
* **derived:** follows directly from an observed mechanism or a known property of the method.
* **anticipated:** expected from the shape of the corpus or the pipeline, not yet measured.

A status is never upgraded without evidence. "Observed in the archived corpus" does not mean "observed in the active corpus".

## 4. Concrete mechanisms (Part B)

Origin shows where the mechanism was first established. *Archived* means the USDA research snapshot; the figures are in issue #5 and are not repeated here.

### B1. Physical and structural extraction

| ID | Mechanism | Guard | Maps to | Origin, status |
|---|---|---|---|---|
| B1.1 | **Page-boundary glue.** A page-break character, or a page transition with none, causes the enumerator that opens the next page to be absorbed into the preceding statement. | Check every page transition for a bare enumerator at the head of the page, and for a prior-page tail that ends mid-sentence. Do this even when no explicit page-break byte exists. | A2, A5 | Archived, observed |
| B1.2 | **OCR or non-verbatim drift.** Extracted text differs from the source (split words, substituted characters) while spans still resolve to plausible text. | Diff extracted statement text against an independent extraction of the same span. Never assume correctness because a span resolves. | A9, A1 | Archived, observed |
| B1.3 | **Silent low-density failure.** One global characters-per-page threshold catches some failed pages and misses partial failures. | Calibrate density thresholds per corpus against known-good and known-bad pages before trusting the flag at scale. | A1 | Archived, observed |
| B1.4 | **Fidelity does not track document age.** Old and new documents can both be degraded. | Measure extraction reliability by source class; never infer it from era. | A1, A9 | Archived, observed |
| B1.5 | **Skeleton mismatch.** Some documents do not follow the expected canonical structure. | Record what is found. Never force a document into an expected skeleton; use null with a reason when a field is absent. | A5, A1 | Archived, observed |
| B1.6 | **Image-only content.** Tables, formulas or measurement figures published as images produce no text, so the obligations they carry vanish without an error. | Detect image regions in source pages; record each as recovered or not recovered under Phase 0; never treat a document with unrecovered image content as complete. | A1, A13 | Aviation, anticipated (pilot ADs 2011-10-09, 2020-26-16, 2025-02-11) |
| B1.7 | **Shared-page bleed.** A source page carries the end of one document and the start of another, so per-document extraction picks up a neighbour's text. | Segment documents explicitly and record segmentation as a provenance step with its own boundaries. | A4, A5 | Aviation, anticipated (Federal Register pages shared between pilot ADs) |

### B2. Metadata and reference integrity

| ID | Mechanism | Guard | Maps to | Origin, status |
|---|---|---|---|---|
| B2.1 | **Stale reference treated as ground truth.** A lookup table of status or ownership stops being maintained, and absences or mismatches after its last update look like anomalies. | Record each reference source's currency date; treat mismatches after it as expected; attach the staleness caveat to every field it feeds. | A8, A7 | Archived, observed |
| B2.2 | **Filesystem metadata carries no age.** Bulk copies give every file the same timestamp. | Never derive document dates or chronology from filesystem metadata. | A7 | Archived, observed |
| B2.3 | **Unresolved cross-source date conflict.** Two sources give different dates for one document, and the more plausible explanation is adopted without checking. | Flag the conflict and leave it unresolved until a primary source confirms an explanation. | A7 | Archived, observed |
| B2.4 | **Identifier-match over-inference.** Documents that share a number, series or name are assumed to be duplicates, companions or successors. | Treat a match as a signal needing verification of purpose, contents and dates, never as a conclusion. | A7, A8 | Archived, observed |
| B2.5 | **Official and unofficial editions diverge.** A working source (such as a consolidated online edition) and the legal edition differ because of amendments between their dates. | Pin each pull to a point-in-time date and hash; log every difference between editions under Phase 0; never silently prefer one. | A7, A1 | Aviation, anticipated (eCFR and annual CFR differ on Part 43 Appendix A) |
| B2.6 | **Reserved or relocated provisions.** A section is reserved and its text moved elsewhere, while older copies still carry it. | Record reserved status and the destination citation; never read text from an older edition as current. | A7, A4 | Aviation, anticipated (§ 43.12) |
| B2.7 | **Supersession and credit chains.** A rule supersedes another, carries over approvals, or gives credit for work done under an earlier rule, so its obligations depend on documents outside the snapshot. | Record supersession, carry-over and credit relationships as explicit references with provenance states; never collapse a chain into the newest document. | A7, A13 | Aviation, anticipated (ADs 2011-10-09, 2026-04-11) |
| B2.8 | **Incorporated-by-reference content.** A rule requires work in accordance with a document that cannot be ingested, so the corpus captures that an obligation exists but not what it requires. | Mark the reference as outside the corpus and not ingestible; any record built on it must say it is incomplete. | A13 | Aviation, anticipated (ADs 2011-10-15, 2020-26-16, 2026-04-11) |
| B2.9 | **Snapshot taken for current state.** Documents are corrected, superseded or rescinded after the snapshot, and outputs read as current. | Keep snapshot dates and an explicit not-monitored flag on every output. | A7 | Aviation, derived |

### B3. Linguistic and obligation structure

| ID | Mechanism | Guard | Maps to | Origin, status |
|---|---|---|---|---|
| B3.1 | **Inherited actor and modality undercount.** Sentence-local modal detection misses obligations whose actor and modal come from a parent opener line governing enumerated children. The same pattern can run across related documents. | Make structural inheritance detection, within and across documents, a first-class extraction feature. The SSTI dual-encoding test is the structural precondition. | A1, A6 | Archived, observed |
| B3.2 | **Section-filter rule failure.** Extracting only from sections with expected headings drops documents that lack them. | Never gate extraction on an assumed section taxonomy; confirm section presence per document. | A1 | Archived, observed |
| B3.3 | **Hedge and defect conflation.** A hedge detector starts treating every hedge as a drafting defect. | Keep hedge detection descriptive at the extraction layer (category, phrase, governing verb, location). Whether a hedge is a defect, a deliberate grant of discretion or neither is a human judgment and never enters the extraction schema or confidence score. | A4, A12 | Archived, derived |
| B3.4 | **Conditional applicability flattened.** Applicability that depends on serial ranges, part numbers, dates or "whichever occurs first" logic is reduced to a single scope statement. | Preserve each applicability condition and its source span separately; never normalize ranges or alternatives into prose. | A1, A2 | Aviation, anticipated (pilot ADs) |

### B4. Measurement and metric integrity

| ID | Mechanism | Guard | Maps to | Origin, status |
|---|---|---|---|---|
| B4.1 | **Positional adjudication.** A scoring or review artifact keyed to list position keeps producing plausible scores after the list is regenerated, against entries that are no longer the same. | Key every gold set, score and review to a stable ID; fail loudly when a referenced ID is missing from the current run. | A12, A11 | Archived, observed |
| B4.2 | **Ambiguous baseline.** One measurement weighted two ways (per registry entry, per statement) yields two numbers quoted as one. | State the weighting with every figure. | A12 | Archived, observed |
| B4.3 | **Look-alike figures.** Two unrelated findings land on similar numbers and get conflated in reporting. | Label every figure with the finding it belongs to, every time. | A12 | Archived, observed |
| B4.4 | **Metric conflation.** Similar counts from different methods (zero extracted statements, missing headings) are assumed to describe the same documents. | Run an explicit overlap check before treating them as one population. | A12 | Archived, observed |
| B4.5 | **Rebuild non-determinism.** Identical input does not yet provably give byte-identical output. | Make reproducibility a hard gate before any stage becomes a substrate for annotation layers. | A10, A11 | Archived, derived |

### B5. Process and tooling (risk multipliers, not data defects)

| ID | Mechanism | Guard | Maps to | Origin, status |
|---|---|---|---|---|
| B5.1 | **Chat-mediated workflow.** Running extraction through interactive model sessions brings context limits, manual prompting, inconsistent coverage, weak reproducibility and loss across session boundaries. | Any stage meant for corpus scale needs a scriptable, session-independent execution path before it is trusted. | A10, A12 | Archived, observed |
| B5.2 | **Restated rather than recomputed results.** A later step repeats an earlier pass's output instead of recomputing it, so an error propagates as fact. | Recompute exit criteria independently of the process that produced the work. | A12 | Archived, derived |

## 5. Adding a mechanism

1. Check §4 first. If the defect is an instance of an existing mechanism, add it to the Phase 0 registry and cite the mechanism ID.
2. Otherwise add a row to the right group with the next ID in that group (B1.8, B2.10, and so on). IDs are never reused or renumbered.
3. Map it to at least one Part A category. If none fits, add a category.
4. Write the guard as something a build plan can check, not an aspiration.
5. Give the origin corpus and a status from §3, with the evidence: a registry ID, a dated finding, or the document that makes it anticipated.
6. When an anticipated mechanism is measured, change its status in place and note the date. Do not delete the earlier status from history; the git log keeps it.

## 6. Definition of done for a build plan

A Phase 0 or extraction build plan is ready for implementation when:

* every mechanism in §4 that applies to its corpus and stage is addressed explicitly, not asserted as already handled;
* every guard it relies on names how it will be checked;
* every figure it reports carries its weighting and the finding it belongs to.

---

*Pre-decisional research methodology. It does not interpret or restate any regulation.*
