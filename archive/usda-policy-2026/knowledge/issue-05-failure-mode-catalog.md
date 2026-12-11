# Failure mode catalog, Stage 00/01 extraction integrity (August 2026)

> [!NOTE]
> **Converted from GitHub issue [#5](https://github.com/IronCloudForge/policyforge/issues/5)**, "Policy Forge — Complete Failure Mode Catalog (Stage 00/01 extraction integrity)", opened by pzedeck on 2026-08-27 and closed once this file reached `main`. The issue had no comments. Everything below the line is the issue body exactly as written; nothing was edited, corrected or updated. Checklists were open work items in the issue and are not a live task list. Like the rest of this archive, it describes the frozen USDA research corpus and is not current USDA policy.

**What it covers:** The consolidated list of ways the pipeline silently lost, distorted or misattributed evidence on the USDA corpus: an abstract distortion taxonomy (Part A) and concrete mechanisms with guards (Part B), such as form-feed page-glue, stale reference metadata, the ~42% inheritance undercount and positional-adjudication defects. Its figures describe the 2026-08-16 snapshot only.

---


**Labels:** `documentation`, `stage-00`, `stage-01`, `failure-mode`, `pre-decisional`

**Assignees:** _(none — reference document, for review)_

---

> **Disclaimer:** This repository and all content within it, including this
> issue, reflect a frozen snapshot of the USDA DR/DM policy corpus captured
> 2026-08-16. It is a research artifact, not an authoritative live source of
> current USDA policy. Official USDA policy may change without notice. Any
> directive numbers, dates, or extraction findings referenced below describe
> the state of this snapshot and the pipeline built against it — not a
> current assessment of USDA policy content, status, or organizational
> practice.

## Purpose

This is the authoritative, standalone catalog of failure modes discovered or
derived across Policy Forge sessions to date. It is not an addendum to any
single document — it consolidates every known way this pipeline has silently
lost, distorted, or misattributed evidence, so any build (Foundry FDE session,
future Stage 00/01 transform, future contributor) can check its design against
the full list rather than whatever subset happened to be in scope at the time.

**Standing framing:** every item below is a threat to the four truths Policy
Forge exists to protect — **document truth, section truth, statement truth,
responsibility truth.** None of these findings license any conclusion about
redundancy, conflict, obsolescence, or consolidation. They are extraction-
integrity findings only, consistent with the project's evidence-before-
intelligence sequencing.

---

## Part A — Abstract distortion categories

These are the general effect-level categories any failure mechanism below maps
into. Kept here as the top-level taxonomy so new mechanisms can be classified
consistently.

- [ ] Drops real obligations
- [ ] Merges separate obligations into one statement
- [ ] Splits one obligation into unusable fragments
- [ ] Creates false obligations from metadata or preamble text
- [ ] Misplaces obligations under the wrong section
- [ ] Loses actor responsibility
- [ ] Corrupts document chronology
- [ ] Corrupts ownership/ OPI metadata
- [ ] Fails to preserve source-span traceability
- [ ] Generates unstable statement identifiers
- [ ] Allows human review to be silently overwritten by rebuilds
- [ ] Reports a plausible-looking aggregate metric computed from the wrong data

---

## Part B — Concrete mechanisms (empirically observed or directly derived)

### B1. Physical / structural extraction failures

- [ ] **Form-feed page-glue.** Page-break `\x0c` characters at the start of a
  line caused the enumerator immediately following to be silently absorbed
  into the preceding statement. Scale: **5,151 form feeds across 330/330
  documents** (supersedes an earlier low-end estimate of 1,395 statements /
  213 docs from a narrower scan). Guard: check every page-boundary transition
  — even without an explicit `\x0c` byte, e.g. in fresh PDF re-extraction —
  for a bare enumerator with no preceding whitespace at the head of the next
  page, or a prior-page tail ending mid-sentence with no terminal punctuation.

- [ ] **OCR word-splitting / non-verbatim drift.** A confirmed subset of
  extracted statements don't match source text verbatim (e.g. `"Thi s
  regulation"`). Guard: checksum/diff `statement_text` against a fresh
  independent extraction of the same span; don't assume correctness just
  because char spans resolve to plausible text.

- [ ] **Silent low-density page failure.** A single global chars-per-page
  threshold is unreliable for flagging failed extraction — it can catch one
  known scanned-page failure while missing a partial failure on a longer
  document. Guard: calibrate density thresholds per-corpus against known-good
  and known-bad ground-truth pages before trusting the flag at scale.

- [ ] **PDF-to-text fidelity varies unpredictably by era and source.** Both
  legacy (pre-2000, bare-enumerator style) and modern scanned documents can
  contain degraded text; age alone doesn't predict which. Guard: don't assume
  document era correlates with extraction reliability without measuring it.

- [ ] **Legacy document skeleton mismatch.** ~64 known legacy documents
  (32 pre-2000) don't follow the modern DR/DM canonical skeleton (header →
  Purpose → Scope → Policy → Roles & Responsibilities → …). Guard: record
  what's actually found; never force a legacy document's fields to match the
  modern skeleton, and use `null` with a reason when a field genuinely isn't
  present rather than a best guess.

### B2. Metadata / reference-integrity failures

- [ ] **Stale reference treated as ground truth.**
  `directivesbynumbercurrentopi.csv/.pdf` is stale past roughly mid-2021 and
  has **zero entries for the SM1078- series** (2025-vintage Secretary's
  Memoranda present in the corpus). Guard: a mismatch or absence in this
  reference for any document dated after ~mid-2021 is EXPECTED, not an
  anomaly — never use this file as authoritative OPI/status ground truth
  without the staleness caveat attached to every field it feeds.

- [ ] **Filesystem metadata carries no age information.** All 313 source PDFs
  share mtime values within a ~40ms bulk-copy window. Guard: never derive
  `header_date` or any chronology signal from filesystem mtime.

- [ ] **Unresolved cross-source date discrepancy (pattern, not just one case).**
  `DR3185-001`: index lists publication date 7/29/2019; the corpus PDF header
  says 4/19/2022. A revision-issued-later explanation is plausible per
  DM0100-001's revision rule but was **not independently confirmed** in-
  session. Guard: treat any single-document date conflict as unresolved and
  flagged, not silently resolved by the more plausible-sounding explanation,
  until a live source check confirms it.

- [ ] **Companion-pair over-inference.** Two documents sharing a
  classification number under different instrument prefixes (e.g.
  `DR2236-001`/`DM2236-001`) can be wrongly assumed duplicate or companion
  status from the number match alone. Guard: number match is a SIGNAL
  requiring individual verification (Purpose statement, table of contents,
  expiration date) — never a standing conclusion. Known candidate series:
  3107, 3160, 3180, 3300, 3440, 3510, 4030, 4200, 4620, 9500, 9610.

### B3. Linguistic / obligation-structure failures

- [ ] **Actor/modality inheritance undercount (~42%).** Sentence-local modal
  detection alone misses obligations that inherit actor + modal verb from a
  parent opener line (e.g. `"The USDA CIO will:"` governing enumerated
  children) rather than repeating them locally. Pilot measurement: inherited,
  actor-and-modality-free obligations equal to **roughly 42% of what
  sentence-local modal detection alone finds.** Second surface: the same
  pattern operates ACROSS documents, in DR/DM companion pairs, not just
  within one. This is the mechanism behind the logged **dual-encoding
  obligation structure** finding (nested/delegated vs. inline governing-modal
  patterns). Guard: structural inheritance detection — both intra-document
  and cross-document — must be a first-class Stage 2 extraction feature, not
  a patch applied after the fact.

- [ ] **Section-filter rule failure.** The heuristic "extract only from
  Policy + Roles & Responsibilities sections" is not corpus-safe — 41/330
  documents have neither header. Guard: never gate extraction on an assumed
  section taxonomy; confirm section presence empirically per document.

- [ ] **Hedge/defect conflation risk.** Standing risk that a hedge-detection
  stage starts treating every hedge it finds as evidence of a drafting
  DEFECT rather than surfacing it as a faithful signal for human policy-owner
  judgment. Guard: hedge/qualifier detection stays purely descriptive at the
  extraction layer (category, matched phrase, governing verb, location);
  whether a hedge is a defect, an intentional discretion grant, or neither is
  a downstream human-review judgment and must never enter the extraction
  schema or confidence score.

### B4. Measurement / metric-integrity failures

- [ ] **Index-boundary / positional-adjudication defect.** A prior
  adjudication script keyed its "correct answer" set to list POSITION
  (1-based, sorted by descending `observation_count`) instead of a stable
  identifier. It still printed a plausible-looking score after the
  underlying list was regenerated — computed against indices that no longer
  referred to the same entities. **General class:** any scoring, adjudication,
  or human-review artifact keyed to list position rather than a stable ID
  (`statement_id`/`actor_id`/`token_id`) silently misattributes results after
  any upstream reorder, rebuild, or re-sort. Guard: all review/gold sets key
  to stable IDs, never row position; fail loudly, not silently, if a
  referenced ID is missing from the current run.

- [ ] **Ambiguous baseline — actor extraction "42%" is two different numbers.**
  The pilot's actor-registry precision is 42.2% **registry-entry-weighted**,
  but 59.9% **statement-weighted** on the same underlying data (n=152 actor
  assignments). These describe different things and should not be quoted
  interchangeably. **Meta-hazard:** this "~42%" is numerically close to, but
  conceptually unrelated to, the separate ~42% actor/modality inheritance-
  undercount figure in B3 — the two must not be conflated in any future
  report or presentation. Guard: state which baseline (registry-weighted vs.
  statement-weighted) and which finding (actor precision vs. inheritance
  undercount) any "42%" claim refers to, every time.

- [ ] **Metric conflation risk — zero-requirement vs. missing-header counts.**
  A prior run logged `37 zero-requirement directives`; the linguistic pilot
  separately found `41/330 documents with neither a Policy nor a Roles &
  Responsibilities header`. These are close in magnitude but measure
  different things (zero extracted requirements vs. missing section
  headers) and should not be assumed to be the same 37–41 documents without
  checking. Guard: treat numerically similar findings from different
  measurement methods as requiring an explicit overlap check, not an assumed
  match.

- [ ] **Rebuild non-determinism.** Identical input must yield byte-identical
  output across independent runs; this has not yet been proven at corpus
  scale for any current pipeline stage. Guard: reproducibility is a hard gate
  before any stage is treated as a stable substrate for downstream annotation
  layers to anchor against.

### B5. Process / tooling constraints (risk multipliers, not data defects)

- [ ] **Browser-mediated LLM workflow constraints.** Earlier extraction
  experiments depended on browser-mediated LLM interaction, creating context-
  size limits, repeated manual prompting, inability to process the full
  corpus consistently, weak reproducibility, and session-boundary loss.
  Guard: any stage intended to run at corpus scale needs a scriptable,
  session-independent execution path — not a chat-mediated one — before it's
  trusted for full-corpus runs.

---

## Scope note

None of the above authorizes building redundancy, conflict, NIST/OSCAL, or
governance capability. Every item here is a guard condition or detection
requirement for **extraction fidelity and measurement integrity only**,
consistent with the project's standing sequencing (corpus integrity →
linguistic understanding → obligation extraction → validation → later
semantic intelligence).

## Definition of done

- [ ] Every mechanism in Part B mapped to at least one category in Part A
- [ ] Each `guard_implication` addressed explicitly in any Stage 00/01 build
      plan before implementation, not asserted as already handled
- [ ] The two "42%" figures (B3 inheritance vs. B4 actor-precision baseline)
      never appear in a report or presentation without their distinguishing
      label
- [ ] This issue kept open and updated as a living catalog — new failure
      mechanisms get added here, not scattered across session handovers
